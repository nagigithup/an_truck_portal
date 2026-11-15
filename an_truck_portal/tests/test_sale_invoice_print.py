import json
from pathlib import Path
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from an_truck_portal.sale_invoice_print import normalize_html


class TestSaleInvoicePrint(IntegrationTestCase):
	def setUp(self):
		super().setUp()
		self.user = frappe.session.user
		frappe.set_user("Administrator")
		self.html = json.loads(
			Path(frappe.get_app_path("an_truck_portal", "print_formats", "sale_invoices.json")).read_text()
		)["html"]
		self.doc = frappe.get_doc(
			{
				"doctype": "Sales Invoice",
				"name": "PRINT-SAFETY-ONLY",
				"docstatus": 0,
				"company": frappe.defaults.get_global_default("company"),
				"customer": frappe.db.get_value("Customer", {"disabled": 0}, "name"),
				"currency": "SAR",
				"net_total": 100,
				"grand_total": 107.25,
				"rounded_total": 107.25,
				"total_taxes_and_charges": 7.25,
				"posting_date": "2026-11-14",
				"due_date": "2026-11-14",
				"items": [
					{
						"item_code": "PRINT-ONLY",
						"item_name": "Print only",
						"qty": 1,
						"rate": 100,
						"net_amount": 100,
						"amount": 100,
						"uom": "Nos",
					}
				],
			}
		)

	def tearDown(self):
		frappe.set_user(self.user)
		super().tearDown()

	def test_optional_ksa_tables_and_custom_customer_field_are_not_required(self):
		exists = frappe.db.exists

		def without_ksa(doctype, name=None, *args, **kwargs):
			if doctype == "DocType" and name in {"ZATCA Phase 1 Business Settings", "Additional Buyer IDs"}:
				return False
			return exists(doctype, name, *args, **kwargs)

		with patch.object(frappe.db, "exists", new=without_ksa):
			html = frappe.render_template(self.html, {"doc": self.doc})
		self.assertIn("107.25", html)
		self.assertIn("7.25", html)
		self.assertNotIn("VAT (subset)", html)
		self.assertNotIn("get_zatca_phase_1_qr_for_invoice(", html)

	def test_totals_follow_the_document_including_zero_and_nonstandard_rates(self):
		for amount in (0, 7.25, 19.5):
			with self.subTest(amount=amount):
				self.doc.total_taxes_and_charges = amount
				self.doc.grand_total = self.doc.rounded_total = 100 + amount
				html = frappe.render_template(self.html, {"doc": self.doc})
				self.assertIn(f"{100 + amount:.2f}", html)
				self.assertNotIn("VAT (subset)", html)

	def test_native_qr_helper_is_used_when_ksa_settings_are_active(self):
		get_value = frappe.db.get_value
		exists = frappe.db.exists
		calls = []

		def has_settings(doctype, name=None, *args, **kwargs):
			if doctype == "DocType" and name == "ZATCA Phase 1 Business Settings":
				return True
			return exists(doctype, name, *args, **kwargs)

		def settings(doctype, *args, **kwargs):
			if doctype == "ZATCA Phase 1 Business Settings":
				return {"status": "Active", "company": self.doc.company}
			return get_value(doctype, *args, **kwargs)

		def qr(name):
			calls.append(name)
			return "NATIVE-QR-HELPER-RESULT"

		self.doc.docstatus = 1
		with (
			patch.object(frappe.db, "exists", new=has_settings),
			patch.object(frappe.db, "get_value", new=settings),
			patch.dict(frappe.get_jenv().globals, {"get_zatca_phase_1_qr_for_invoice": qr}),
		):
			html = frappe.render_template(self.html, {"doc": self.doc})
		self.assertEqual(calls, [self.doc.name])
		self.assertIn("data:image/png;base64,NATIVE-QR-HELPER-RESULT", html)

	def test_normalizer_preserves_custom_design_and_is_rerunnable(self):
		self.assertEqual(normalize_html(self.html), self.html)
		custom = self.html + "\n<!-- Site-specific presentation -->"
		self.assertEqual(normalize_html(custom), custom)
		self.assertEqual(normalize_html("Unrelated user print format"), "Unrelated user print format")
