"""Native ERPNext setup and disposable QA masters, never an installation hook."""

import frappe
from frappe.utils import nowdate


def prepare():
	if not frappe.conf.get("consolidation_rehearsal") or not frappe.local.site.startswith(
		"an-truck-consolidation-"
	):
		raise RuntimeError("Disposable consolidation site marker is required")
	frappe.set_user("Administrator")
	configured = frappe.defaults.get_global_default("company")
	if configured and configured != "AN Consolidation QA":
		return {"existing_configuration_preserved": True}
	from erpnext.setup.setup_wizard.setup_wizard import setup_complete

	year = nowdate()[:4]
	setup_complete(
		frappe._dict(
			company_name="AN Consolidation QA",
			company_abbr="ACQ",
			country="Saudi Arabia",
			currency="SAR",
			chart_of_accounts="Standard",
			domain="Distribution",
			fy_start_date=f"{year}-01-01",
			fy_end_date=f"{year}-12-31",
		)
	)
	company = frappe.get_doc("Company", "AN Consolidation QA")
	company.custom_warranty_timezone = "Asia/Riyadh"
	company.save()
	if not frappe.db.exists("Company", "AN Consolidation Other QA"):
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": "AN Consolidation Other QA",
				"abbr": "ACO",
				"country": "Saudi Arabia",
				"default_currency": "SAR",
				"chart_of_accounts": "Standard",
				"create_chart_of_accounts_based_on": "Standard Template",
				"custom_warranty_timezone": "Asia/Riyadh",
			}
		).insert()
	for name in ("AN Consolidation Trucks", "قطع غيار الشاحنات"):
		if not frappe.db.exists("Item Group", name):
			frappe.get_doc(
				{
					"doctype": "Item Group",
					"item_group_name": name,
					"parent_item_group": "All Item Groups",
					"is_group": 0,
				}
			).insert()
	settings = frappe.get_single("AN Truck Settings")
	settings.vehicle_item_group = "AN Consolidation Trucks"
	settings.voucher_company = company.name
	settings.save()
	stock = frappe.get_single("Stock Settings")
	stock.enable_serial_and_batch_no_for_item = 1
	stock.save()
	customer = frappe.get_doc(
		{
			"doctype": "Customer",
			"customer_name": "AN Consolidation QA Buyer",
			"customer_type": "Company",
			"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
			"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name"),
		}
	).insert()
	supplier = frappe.get_doc(
		{
			"doctype": "Supplier",
			"supplier_name": "AN Consolidation QA Supplier",
			"supplier_type": "Company",
			"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"),
		}
	).insert()
	warehouse = frappe.db.get_value(
		"Warehouse", {"company": company.name, "disabled": 0, "is_group": 0}, "name"
	)
	item = frappe.get_doc(
		{
			"doctype": "Item",
			"item_code": "AN-CONSOLIDATION-QA-TRUCK",
			"item_name": "Consolidation QA Truck",
			"item_group": settings.vehicle_item_group,
			"stock_uom": "Nos",
			"is_stock_item": 1,
			"has_serial_no": 1,
		}
	).insert()
	template = frappe.get_doc(
		{
			"doctype": "Vehicle Specification Template",
			"template_name": "Consolidation QA",
			"item_code": item.name,
			"model": "QA",
			"horsepower_hp": 460,
		}
	).insert()
	from an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template import (
		publish_template,
	)

	publish_template(template.name)
	import_file = frappe.get_doc(
		{
			"doctype": "Vehicle Import File",
			"import_title": "Consolidation QA",
			"company": company.name,
			"supplier": supplier.name,
			"supplier_currency": "SAR",
			"total_expected_vehicles": 11,
			"transaction_exchange_rate": 1,
		}
	).insert()
	receipt = frappe.new_doc("Purchase Receipt")
	receipt.update(
		{
			"company": company.name,
			"supplier": supplier.name,
			"currency": "SAR",
			"custom_vehicle_import_file": import_file.name,
		}
	)
	for start, qty in ((1, 1), (2, 10)):
		receipt.append(
			"items",
			{
				"item_code": item.name,
				"qty": qty,
				"rate": 1000,
				"warehouse": warehouse,
				"cost_center": company.cost_center,
				"serial_no": "\n".join(f"AN-QA-VIN-{n:05}" for n in range(start, start + qty)),
				"use_serial_batch_fields": 1,
				"custom_vehicle_specification_template": template.name,
			},
		)
	receipt.insert()
	receipt.submit()
	frappe.db.commit()  # Explicit, labelled fixtures on the isolated temporary database only.
	return {
		"company": company.name,
		"customer": customer.name,
		"receipt": receipt.name,
		"vehicle_count": frappe.db.count("Vehicle Master"),
	}


def complete_validation_context():
	"""Add the native bank/tax/sold-VIN cases required by existing integration tests."""
	if not frappe.conf.get("consolidation_rehearsal") or not frappe.local.site.startswith(
		"an-truck-consolidation-"
	):
		raise RuntimeError("Disposable consolidation site marker is required")
	frappe.set_user("Administrator")
	company = frappe.get_doc("Company", "AN Consolidation QA")
	from erpnext.setup.setup_wizard.operations.install_fixtures import create_bank_account

	if not company.default_bank_account:
		bank = frappe.db.get_value(
			"Account",
			{"company": company.name, "account_name": "Consolidation QA Bank", "is_group": 0},
			"name",
		)
		if bank:
			company.default_bank_account = bank
			company.save()
		else:
			create_bank_account(
				frappe._dict(company_name=company.name, bank_account="Consolidation QA Bank", set_default=1)
			)
	for name in ("Wire Transfer", "Cheque"):
		if not frappe.db.exists("Mode of Payment", name):
			frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": name, "type": "Bank"}).insert()
	if not frappe.db.exists("Account", {"company": company.name, "account_type": "Tax", "is_group": 0}):
		parent = frappe.db.get_value(
			"Account",
			{"company": company.name, "root_type": "Liability", "is_group": 1, "account_type": "Tax"},
			"name",
		)
		if not parent:
			parent = frappe.db.get_value(
				"Account", {"company": company.name, "root_type": "Liability", "is_group": 1}, "name"
			)
		frappe.get_doc(
			{
				"doctype": "Account",
				"account_name": "Consolidation QA VAT",
				"company": company.name,
				"parent_account": parent,
				"is_group": 0,
				"account_type": "Tax",
				"account_currency": "SAR",
			}
		).insert()
	vehicle = frappe.get_doc("Vehicle Master", "AN-QA-VIN-00001")
	if not vehicle.sales_invoice:
		invoice = frappe.new_doc("Sales Invoice")
		invoice.update(
			{
				"company": company.name,
				"customer": "AN Consolidation QA Buyer",
				"currency": "SAR",
				"update_stock": 1,
				"custom_vehicle_import_file": vehicle.vehicle_import_file,
			}
		)
		invoice.append(
			"items",
			{
				"item_code": vehicle.item_code,
				"qty": 1,
				"rate": 2000,
				"warehouse": vehicle.warehouse,
				"income_account": company.default_income_account,
				"expense_account": company.default_expense_account,
				"cost_center": company.cost_center,
				"custom_vehicle_master": vehicle.name,
				"custom_vin": vehicle.vin,
				"serial_no": vehicle.vin,
				"use_serial_batch_fields": 1,
			},
		)
		invoice.insert()
		invoice.submit()
	frappe.db.commit()  # Only the newly created isolated QA database.
	return {"sold_fixture": vehicle.name}


def prepare_provider_context():
	"""Real login/branch fixtures confined to a labelled disposable clean site."""
	if not frappe.conf.get("consolidation_rehearsal") or not frappe.local.site.startswith(
		"an-truck-consolidation-"
	):
		raise RuntimeError("Disposable consolidation site marker is required")
	frappe.set_user("Administrator")
	from an_truck_portal.warranty.setup import PROVIDER_USER

	provider = frappe.get_doc(
		{
			"doctype": "Warranty Provider",
			"provider_name": "AN Consolidation Browser Provider",
			"active": 1,
			"status": "Active",
		}
	).insert()
	contract = frappe.get_doc(
		{
			"doctype": "Warranty Provider Contract",
			"contract_number": "AN-CONSOLIDATION-BROWSER",
			"warranty_provider": provider.name,
			"contract_type": "Fixed Period",
			"status": "Active",
			"start_date": "2020-01-01",
			"end_date": "2035-12-31",
		}
	).insert()
	category = frappe.get_doc(
		{
			"doctype": "Warranty Coverage Category",
			"category_name": "AN Consolidation Browser Engine",
			"active": 1,
		}
	).insert()
	coverage = frappe.get_doc(
		{
			"doctype": "Warranty Coverage Template",
			"template_name": "AN Consolidation Browser Coverage",
			"active": 1,
			"duration": 2,
			"duration_unit": "Years",
			"coverage_items": [{"coverage_category": category.name, "covered": 1}],
		}
	).insert()
	warranty = frappe.get_doc(
		{
			"doctype": "Vehicle Warranty",
			"vehicle_master": "AN-QA-VIN-00001",
			"coverage_template": coverage.name,
			"warranty_provider": provider.name,
			"provider_contract": contract.name,
			"warranty_start_date": nowdate(),
			"status": "Active",
		}
	).insert()
	users = []
	for code in ("A", "B"):
		branch = frappe.get_doc(
			{
				"doctype": "Warranty Provider Branch",
				"warranty_provider": provider.name,
				"branch_name": "Browser Branch " + code,
				"branch_code": "AN-QA-" + code,
				"city": "Riyadh",
				"active": 1,
			}
		).insert()
		claim = frappe.get_doc(
			{
				"doctype": "Warranty Claim",
				"custom_vehicle_warranty": warranty.name,
				"custom_warranty_provider_branch": branch.name,
				"complaint_date": nowdate(),
				"complaint": "Consolidation browser claim " + code,
				"custom_internal_notes": "CONSOLIDATION PRIVATE COMPANY REVIEW",
			}
		).insert()
		password = frappe.generate_hash(length=32)
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "an-consolidation-provider-" + code.lower() + "@example.invalid",
				"first_name": "Browser Provider " + code,
				"enabled": 1,
				"user_type": "Website User",
				"send_welcome_email": 0,
				"new_password": password,
			}
		).insert()
		user.add_roles(PROVIDER_USER)
		frappe.get_doc(
			{
				"doctype": "Warranty Provider User Access",
				"user": user.name,
				"warranty_provider": provider.name,
				"warranty_provider_branch": branch.name,
				"all_branches": 0,
				"active": 1,
			}
		).insert()
		users.append({"user": user.name, "password": password, "branch": branch.name, "claim": claim.name})
	frappe.db.commit()
	return {"provider": provider.name, "warranty": warranty.name, "vin": warranty.vin, "users": users}


def complete_desk_setup():
	"""Finish Frappe's native wizard after the ERPNext fixture stage succeeded."""
	if not frappe.conf.get("consolidation_rehearsal") or not frappe.local.site.startswith(
		"an-truck-consolidation-"
	):
		raise RuntimeError("Disposable consolidation site marker is required")
	frappe.set_user("Administrator")
	from frappe.desk.page.setup_wizard.setup_wizard import enable_setup_wizard_complete, setup_complete

	# prepare() already ran ERPNext's actual setup-complete hook. Reflect that
	# completed stage, then let native Frappe finish its remaining wizard stages.
	enable_setup_wizard_complete("erpnext")
	result = setup_complete(
		{
			"language": "English",
			"lang": "en",
			"country": "Saudi Arabia",
			"currency": "SAR",
			"timezone": "Asia/Riyadh",
			"company_name": "AN Consolidation QA",
			"company_abbr": "ACQ",
			"enable_telemetry": 0,
		}
	)
	frappe.db.commit()
	return {"native_wizard_result": result, "setup_complete": frappe.is_setup_complete()}
