"""Run each migrated business event exactly once during the two-app transition."""

import frappe

SOURCE_EVENTS = {
	"Quotation": {
		"validate": "an_truck_portal.vehicle_quotation.validate_quotation",
		"before_update_after_submit": "an_truck_portal.vehicle_quotation.validate_quotation",
		"before_cancel": "an_truck_portal.vehicle_quotation.validate_quotation",
	},
	"Company": {"validate": "an_truck_portal.warranty.timezone.validate_company_warranty_timezone"},
	"Warranty Claim": {
		"before_validate": "an_truck_portal.warranty.claim.before_validate_warranty_claim",
		"validate": "an_truck_portal.warranty.claim.validate_warranty_claim",
		"on_trash": "an_truck_portal.warranty.claim.prevent_warranty_claim_delete",
	},
	"File": {"validate": ["an_truck_portal.warranty.claim.validate_claim_file"]},
	"Purchase Order": {"validate": "an_truck_portal.services.validate_import_file_for_purchase_doc"},
	"Purchase Receipt": {
		"before_validate": "an_truck_portal.services.before_validate_purchase_receipt",
		"on_submit": "an_truck_portal.services.on_submit_purchase_receipt",
		"on_cancel": "an_truck_portal.services.on_cancel_purchase_receipt",
	},
	"Purchase Invoice": {"validate": "an_truck_portal.services.validate_purchase_invoice"},
	"Landed Cost Voucher": {
		"validate": "an_truck_portal.services.validate_landed_cost_voucher",
		"on_submit": "an_truck_portal.services.on_landed_cost_change",
		"on_cancel": "an_truck_portal.services.on_landed_cost_change",
	},
	"Payment Entry": {"validate": "an_truck_portal.services.validate_payment_entry"},
	"Vehicle": {"validate": "an_truck_portal.services.validate_vehicle_registration"},
	"Sales Order": {
		"on_submit": "an_truck_portal.services.on_submit_sales_order",
		"on_cancel": "an_truck_portal.services.on_cancel_sales_order",
	},
	"Delivery Note": {
		"before_validate": "an_truck_portal.services.prepare_vehicle_stock_serials",
		"on_submit": "an_truck_portal.services.on_submit_delivery_note",
		"on_cancel": "an_truck_portal.services.on_cancel_delivery_note",
	},
	"Sales Invoice": {
		"before_validate": "an_truck_portal.services.prepare_vehicle_stock_serials",
		"on_submit": "an_truck_portal.services.on_submit_sales_invoice",
		"on_cancel": "an_truck_portal.services.on_cancel_sales_invoice",
	},
}


def dispatch(doc, method=None):
	if "an_truck" in frappe.get_installed_apps():
		return
	methods = SOURCE_EVENTS.get(doc.doctype, {}).get(method, [])
	for path in methods if isinstance(methods, list) else [methods]:
		frappe.get_attr(path)(doc, method)


def expire_vehicle_warranties():
	if "an_truck" not in frappe.get_installed_apps():
		from an_truck_portal.warranty.tasks import expire_vehicle_warranties as run

		return run()


def send_warranty_expiry_reminders():
	if "an_truck" not in frappe.get_installed_apps():
		from an_truck_portal.warranty.tasks import send_warranty_expiry_reminders as run

		return run()
