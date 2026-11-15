"""Native document retries must survive rollback and loss of the Redis cache."""

from uuid import uuid4

import frappe
from frappe.tests import IntegrationTestCase

from an_truck_portal.api import spare_parts_sales
from an_truck_portal.api.sales import create_sales_document, record_customer_payment
from an_truck_portal.api.spare_parts_pricing import save_pricing
from an_truck_portal.request_safety import CreationRequest


class TestRequestSafety(IntegrationTestCase):
	def setUp(self):
		super().setUp()
		self.user = frappe.session.user
		frappe.set_user("Administrator")
		self.key = uuid4().hex
		base = frappe.db.get_value("Vehicle Master", {}, ["company", "item_code"], as_dict=True)
		self.data = {
			"company": base.company,
			"customer": frappe.db.get_value("Customer", {"disabled": 0}, "name"),
			"items": [{"item_code": base.item_code, "qty": 1, "rate": 100}],
		}
		self.cache_key = f"an_truck_portal:sales:Quotation:Administrator:{self.data['customer']}:{self.key}"

	def tearDown(self):
		frappe.cache.delete_value(self.cache_key)
		frappe.set_user(self.user)
		super().tearDown()

	def create(self, **kwargs):
		return create_sales_document("Quotation", self.data, idempotency_key=self.key, **kwargs)

	def test_rolled_back_creation_can_be_retried(self):
		frappe.db.savepoint("request_rollback")
		self.create()
		frappe.db.rollback(save_point="request_rollback")
		result = self.create()
		self.assertTrue(frappe.db.exists("Quotation", result["name"]))

	def test_reusing_a_key_with_changed_data_is_rejected(self):
		self.create()
		self.data["items"][0]["qty"] = 2
		with self.assertRaises(frappe.ValidationError):
			self.create()

	def test_retry_without_redis_does_not_create_another_document(self):
		first = self.create()
		frappe.cache.delete_value(self.cache_key)
		second = self.create()
		self.assertEqual(first["name"], second["name"])

	def test_request_scope_includes_actor_and_rechecks_read_permission(self):
		first = self.create()
		request = CreationRequest("Quotation", "sales_document", self.key, {})
		admin_token = request.token
		frappe.set_user("Guest")
		self.assertNotEqual(admin_token, CreationRequest("Quotation", "sales_document", self.key, {}).token)
		# Even a request object made by an authorized actor cannot bypass a later
		# permission change when its previously created result is retrieved.
		with self.assertRaises(frappe.PermissionError):
			request.existing()
		frappe.set_user("Administrator")
		self.assertTrue(frappe.db.exists("Quotation", first["name"]))

	def test_competing_insert_reuses_result_without_duplicate_popup(self):
		first = self.create()
		request = CreationRequest(
			"Quotation",
			"sales_document",
			self.key,
			{"data": self.data, "source": None, "submit": 0},
		)
		copy = frappe.copy_doc(frappe.get_doc("Quotation", first["name"]))
		frappe.msgprint("Earlier notice", alert=True)
		messages = list(frappe.local.message_log)
		existing, created = request.insert(copy)
		self.assertFalse(created)
		self.assertEqual(existing.name, first["name"])
		self.assertEqual(frappe.local.message_log, messages)

	def test_spare_parts_retail_and_center_credit_sales_deduct_once(self):
		co = frappe.get_doc("Company", self.data["company"])
		warehouse = frappe.db.get_value(
			"Warehouse", {"company": co.name, "disabled": 0, "is_group": 0}, "name"
		)
		item = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": "Request stock " + self.key,
				"item_name": "Request stock " + self.key,
				"item_group": "قطع غيار الشاحنات",
				"stock_uom": "Nos",
				"is_stock_item": 1,
			}
		).insert()
		receipt = frappe.get_doc(
			{
				"doctype": "Stock Entry",
				"stock_entry_type": "Material Receipt",
				"company": co.name,
				"items": [
					{
						"item_code": item.name,
						"qty": 10,
						"basic_rate": 40,
						"t_warehouse": warehouse,
						"expense_account": co.default_expense_account,
						"cost_center": co.cost_center,
					}
				],
			}
		).insert()
		receipt.submit()
		lists = []
		for label in ("Retail", "Supply"):
			lists.append(
				frappe.get_doc(
					{
						"doctype": "Price List",
						"price_list_name": label + self.key,
						"enabled": 1,
						"selling": 1,
						"currency": co.default_currency,
					}
				)
				.insert()
				.name
			)
		frappe.db.set_single_value("Selling Settings", "selling_price_list", lists[0])
		frappe.db.set_single_value("Selling Settings", "custom_spare_parts_supply_price_list", lists[1])
		save_pricing(item.name, co.name, 100, 70)
		data = {
			"company": co.name,
			"customer": self.data["customer"],
			"sale_type": "retail",
			"source_warehouse": warehouse,
			"items": [{"item_code": item.name, "qty": 2}],
		}
		first = spare_parts_sales.create(data, submit_now=1, idempotency_key=self.key)
		second = spare_parts_sales.create(data, submit_now=1, idempotency_key=self.key)
		self.assertEqual(first["name"], second["name"])
		self.assertEqual(
			frappe.db.get_value("Bin", {"item_code": item.name, "warehouse": warehouse}, "actual_qty"), 8
		)
		self.assertEqual(frappe.db.count("Stock Ledger Entry", {"voucher_no": first["name"]}), 1)
		self.assertEqual(frappe.get_doc("Sales Invoice", first["name"]).items[0].rate, 100)
		provider = frappe.get_doc(
			{
				"doctype": "Warranty Provider",
				"provider_name": "Request " + self.key,
				"active": 1,
				"status": "Active",
				"custom_sales_customer": self.data["customer"],
			}
		).insert()
		data.update(sale_type="center", center_type="Warranty Provider", center=provider.name)
		third = spare_parts_sales.create(data, submit_now=1, idempotency_key=self.key + "supply")
		invoice = frappe.get_doc("Sales Invoice", third["name"])
		self.assertEqual(invoice.items[0].rate, 70)
		self.assertEqual(invoice.outstanding_amount, invoice.rounded_total or invoice.grand_total)
		self.assertEqual(
			frappe.db.get_value("Bin", {"item_code": item.name, "warehouse": warehouse}, "actual_qty"), 6
		)
		self.assertEqual(frappe.db.count("Stock Ledger Entry", {"voucher_no": third["name"]}), 1)

	def test_payment_retry_is_persistent_and_cannot_change_amount(self):
		co = frappe.get_doc("Company", self.data["company"])
		item = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": "Request service " + self.key,
				"item_name": "Request service " + self.key,
				"item_group": "All Item Groups",
				"stock_uom": "Nos",
				"is_stock_item": 0,
			}
		).insert()
		invoice = frappe.get_doc(
			{
				"doctype": "Sales Invoice",
				"company": co.name,
				"customer": self.data["customer"],
				"items": [
					{
						"item_code": item.name,
						"qty": 1,
						"rate": 100,
						"income_account": co.default_income_account,
						"cost_center": co.cost_center,
					}
				],
			}
		).insert()
		invoice.submit()
		mode = frappe.get_doc(
			{
				"doctype": "Mode of Payment",
				"mode_of_payment": "Request " + self.key,
				"type": "Cash",
				"enabled": 1,
				"accounts": [{"company": co.name, "default_account": co.default_cash_account}],
			}
		).insert()
		data = {"amount": 40, "mode_of_payment": mode.name}
		first = record_customer_payment(invoice.name, data, self.key)
		second = record_customer_payment(invoice.name, data, self.key)
		self.assertEqual(first["name"], second["name"])
		self.assertEqual(frappe.db.count("Payment Entry Reference", {"reference_name": invoice.name}), 1)
		self.assertEqual(
			frappe.db.get_value("Sales Invoice", invoice.name, "outstanding_amount"), invoice.grand_total - 40
		)
		with self.assertRaises(frappe.ValidationError):
			record_customer_payment(invoice.name, {**data, "amount": 30}, self.key)
