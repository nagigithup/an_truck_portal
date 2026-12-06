from pathlib import Path

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.modules.import_file import import_file_by_path, read_doc_from_file

from an_truck_portal.access import APP_ROLE


def _ensure_role():
	if not frappe.db.exists("Role", APP_ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": APP_ROLE, "desk_access": 1}).insert()


def _ensure_custom_fields():
	create_custom_fields(
		{
			"Sales Invoice Item": [
				{
					"fieldname": "custom_center_sales_report",
					"label": "Center Sales Report",
					"fieldtype": "Link",
					"options": "Center Sales Report",
					"insert_after": "item_code",
					"read_only": 1,
					"unique": 1,
				},
			],
			"Selling Settings": [
				{
					"fieldname": "custom_spare_parts_supply_price_list",
					"label": "Spare Parts Supply Price List",
					"fieldtype": "Link",
					"options": "Price List",
					"insert_after": "selling_price_list",
				},
			],
			"Warranty Provider": [
				{
					"fieldname": "custom_sales_customer",
					"label": "Sales Customer",
					"fieldtype": "Link",
					"options": "Customer",
					"insert_after": "supplier",
				},
				{
					"fieldname": "custom_company_parts_warehouse",
					"label": "Company Parts Warehouse",
					"fieldtype": "Link",
					"options": "Warehouse",
					"insert_after": "custom_sales_customer",
					"read_only": 1,
				},
			],
			"Warranty Provider Branch": [
				{
					"fieldname": "custom_sales_customer",
					"label": "Sales Customer",
					"fieldtype": "Link",
					"options": "Customer",
					"insert_after": "warranty_provider",
				},
				{
					"fieldname": "custom_company_parts_warehouse",
					"label": "Company Parts Warehouse",
					"fieldtype": "Link",
					"options": "Warehouse",
					"insert_after": "custom_sales_customer",
					"read_only": 1,
				},
			],
		},
		ignore_validate=True,
		update=True,
	)


def after_install():
	from an_truck_portal.consolidation.migration import ensure_legacy_assets, fresh_install_metadata

	fresh_install_metadata()
	_ensure_role()
	_ensure_custom_fields()
	ensure_single_truck_cost_fields()
	ensure_serial_revaluation_fields()
	ensure_sales_request_fields()
	ensure_legacy_assets()
	ensure_apps_screen_route()
	ensure_delivery_note_print_format()


def after_migrate():
	from an_truck_portal.consolidation.migration import ensure_legacy_assets

	_ensure_role()
	_ensure_custom_fields()
	ensure_single_truck_cost_fields()
	ensure_serial_revaluation_fields()
	ensure_sales_request_fields()
	ensure_legacy_assets()
	ensure_apps_screen_route()
	ensure_delivery_note_print_format()


def ensure_delivery_note_print_format():
	"""Synchronize the shipped renderer while retaining site print permissions and defaults."""
	from an_truck_portal.api.delivery_notes import DOCTYPE, PRINT_FORMAT

	format_dir = Path(
		frappe.get_app_path("an_truck_portal", "an_truck", "print_format", "an_truck_delivery_note")
	)
	format_path = str(format_dir / "an_truck_delivery_note.json")
	definition = read_doc_from_file(format_path)
	if not frappe.db.exists("Print Format", PRINT_FORMAT):
		import_file_by_path(format_path)
	fields = (
		"doc_type",
		"module",
		"standard",
		"custom_format",
		"print_format_for",
		"print_format_type",
		"raw_printing",
		"pdf_generator",
		"paper_size",
		"print_format_builder",
		"print_format_builder_beta",
	)
	meta = frappe.get_meta("Print Format")
	desired = {field: definition[field] for field in fields if meta.has_field(field)}
	desired["html"] = (format_dir / "an_truck_delivery_note.html").read_text(encoding="utf-8")
	current = frappe.db.get_value("Print Format", PRINT_FORMAT, list(desired), as_dict=True)
	if updates := {field: value for field, value in desired.items() if current[field] != value}:
		frappe.db.set_value("Print Format", PRINT_FORMAT, updates)
		frappe.clear_document_cache("Print Format", PRINT_FORMAT)

	if frappe.get_meta(DOCTYPE).default_print_format:
		return
	if not frappe.db.exists("Print Format", {"name": PRINT_FORMAT, "doc_type": DOCTYPE, "disabled": 0}):
		return
	frappe.make_property_setter(
		{
			"doctype": DOCTYPE,
			"doctype_or_field": "DocType",
			"property": "default_print_format",
			"property_type": "Data",
			"value": PRINT_FORMAT,
		}
	)


def ensure_apps_screen_route():
	"""Keep this app's persisted icon aligned with its authoritative route hook."""
	from an_truck_portal.hooks import add_to_apps_screen

	if not frappe.db.exists("DocType", "Desktop Icon"):
		return 0

	app = add_to_apps_screen[0]
	updated = 0
	for icon in frappe.get_all(
		"Desktop Icon",
		filters={"app": app["name"], "label": app["title"], "icon_type": "App"},
		fields=["name", "link", "link_type"],
	):
		if icon.link == app["route"] and icon.link_type == "External":
			continue
		frappe.db.set_value("Desktop Icon", icon.name, {"link": app["route"], "link_type": "External"})
		updated += 1
	if updated:
		from frappe.desk.doctype.desktop_icon.desktop_icon import clear_every_users_desktop_icons

		clear_every_users_desktop_icons()
	return updated


def ensure_sales_request_fields():
	"""Nullable audit fields/indexes only; no backfill of historical documents."""
	create_custom_fields(
		{
			doctype: [
				{
					"fieldname": "custom_portal_sales_request",
					"fieldtype": "Data",
					"label": "Portal Sales Request",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
					"print_hide": 1,
					"unique": 1,
				},
				{
					"fieldname": "custom_portal_sales_payload",
					"fieldtype": "Data",
					"label": "Portal Sales Payload",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
					"print_hide": 1,
				},
			]
			for doctype in ("Quotation", "Sales Order", "Sales Invoice")
		},
		update=True,
	)


def ensure_single_truck_cost_fields():
	"""Additive audit fields only; existing vouchers and receipts are untouched."""
	create_custom_fields(
		{
			"Landed Cost Voucher": [
				{
					"fieldname": "custom_portal_truck_cost_vehicle",
					"label": "Single-Truck Cost Vehicle",
					"fieldtype": "Link",
					"options": "Vehicle Master",
					"insert_after": "company",
					"read_only": 1,
					"no_copy": 1,
					"depends_on": "eval:doc.custom_portal_truck_cost_vehicle",
				},
				{
					"fieldname": "custom_portal_truck_cost_request",
					"label": "Single-Truck Cost Request",
					"fieldtype": "Data",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
					"unique": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_payload",
					"label": "Single-Truck Cost Payload",
					"fieldtype": "Data",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
				},
			]
		},
		update=True,
	)


def ensure_serial_revaluation_fields():
	"""Audit links on a native document and a derived VM value; no data backfill."""
	create_custom_fields(
		{
			"Stock Reconciliation": [
				{
					"fieldname": "custom_portal_truck_cost_vehicle",
					"label": "Single-Truck Cost Vehicle",
					"fieldtype": "Link",
					"options": "Vehicle Master",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_vehicle_import_file",
					"label": "Vehicle Import File",
					"fieldtype": "Link",
					"options": "Vehicle Import File",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_receipt",
					"label": "Original Purchase Receipt",
					"fieldtype": "Link",
					"options": "Purchase Receipt",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_receipt_item",
					"label": "Original Purchase Receipt Item",
					"fieldtype": "Data",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_amount",
					"label": "Requested Additional Cost",
					"fieldtype": "Currency",
					"options": "Company:company:default_currency",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_description",
					"label": "Cost Description",
					"fieldtype": "Small Text",
					"read_only": 1,
					"no_copy": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_request",
					"label": "Single-Truck Cost Request",
					"fieldtype": "Data",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
					"unique": 1,
				},
				{
					"fieldname": "custom_portal_truck_cost_payload",
					"label": "Single-Truck Cost Payload",
					"fieldtype": "Data",
					"hidden": 1,
					"read_only": 1,
					"no_copy": 1,
				},
			],
			"Vehicle Master": [
				{
					"fieldname": "custom_portal_serial_cost_adjustment",
					"label": "Serial Valuation Adjustment",
					"fieldtype": "Currency",
					"options": "cost_currency",
					"read_only": 1,
					"no_copy": 1,
					"insert_after": "landed_cost_added",
				},
			],
		},
		update=True,
	)
