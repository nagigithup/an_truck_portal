"""Read-only, secret-free inventories for consolidation rehearsal and review."""

import hashlib
import json
import re

import frappe

BUSINESS_TYPES = (
	"AN Truck Settings",
	"Vehicle Import File",
	"Vehicle Master",
	"Vehicle Specification Template",
	"Vehicle Technical Specification",
	"Vehicle Warranty",
	"Vehicle Warranty Coverage Item",
	"Warranty Claim Document",
	"Warranty Claim Part",
	"Warranty Claim Service",
	"Warranty Coverage Category",
	"Warranty Coverage Item",
	"Warranty Coverage Template",
	"Warranty Provider",
	"Warranty Provider Branch",
	"Warranty Provider Contract",
	"Warranty Provider User Access",
	"Center Sales Report",
	"Warranty Claim",
	"Quotation",
	"Quotation Item",
	"Sales Order",
	"Sales Order Item",
	"Sales Invoice",
	"Sales Invoice Item",
	"Delivery Note",
	"Delivery Note Item",
	"Purchase Order",
	"Purchase Order Item",
	"Purchase Receipt",
	"Purchase Receipt Item",
	"Purchase Invoice",
	"Purchase Invoice Item",
	"Payment Entry",
	"Payment Entry Reference",
	"Landed Cost Voucher",
	"Landed Cost Item",
	"Stock Reconciliation",
	"Stock Reconciliation Item",
	"Stock Entry",
	"Stock Entry Detail",
	"GL Entry",
	"Stock Ledger Entry",
	"Bin",
	"Serial No",
	"Serial and Batch Bundle",
	"Serial and Batch Entry",
	"Customer",
	"Supplier",
	"Address",
	"Dynamic Link",
	"Contact",
	"Item",
	"Item Price",
	"Price List",
	"Warehouse",
	"Company",
	"File",
)
CONFIG_TYPES = (
	"Client Script",
	"Server Script",
	"Custom Field",
	"Property Setter",
	"Custom DocPerm",
	"Print Format",
	"Workflow",
	"Workflow State",
	"Workflow Action Master",
	"Notification",
	"Email Template",
	"Report",
	"Page",
	"Workspace",
	"Workspace Sidebar",
	"Sidebar",
	"Custom Sidebar",
	"Web Form",
	"Web Page",
	"Website Settings",
	"Scheduled Job Type",
	"Role",
	"Role Profile",
	"User Permission",
	"DocPerm",
)
OLD_REFERENCE = re.compile(r"(?<![\w.])an_truck(?![\w])(?:[./][\w/&%+\-]+)*")


def _digest(rows):
	return hashlib.sha256(frappe.as_json(rows).encode()).hexdigest()


def snapshot():
	"""Capture actual rows without exporting customer, financial or secret values."""
	result = {
		"site": frappe.local.site,
		"installed_apps": frappe.get_installed_apps(),
		"business": {},
		"customizations": {},
		"persistent_references": [],
		"modules": frappe.get_all(
			"Module Def",
			filters={"app_name": ["in", ["an_truck", "an_truck_portal"]]},
			fields=["name", "app_name", "custom"],
		),
	}
	job_names = frappe.get_all(
		"Scheduled Job Type",
		filters={
			"method": [
				"in",
				[
					"an_truck.warranty.tasks.expire_vehicle_warranties",
					"an_truck.warranty.tasks.send_warranty_expiry_reminders",
					"an_truck_portal.consolidation.events.expire_vehicle_warranties",
					"an_truck_portal.consolidation.events.send_warranty_expiry_reminders",
				],
			]
		},
		pluck="name",
	)
	job_history = (
		frappe.get_all(
			"Scheduled Job Log",
			filters={"scheduled_job_type": ["in", job_names]},
			fields=["*"],
			order_by="name",
			limit_page_length=0,
		)
		if job_names
		else []
	)
	result["scheduler_history"] = {"count": len(job_history), "sha256": _digest(job_history)}
	for doctype in BUSINESS_TYPES:
		if not frappe.db.exists("DocType", doctype):
			continue
		meta = frappe.get_meta(doctype)
		if meta.issingle:
			rows = frappe.db.sql(
				"select field,value from tabSingles where doctype=%s order by field", doctype, as_dict=True
			)
		else:
			rows = frappe.db.sql(f"select * from `tab{doctype}` order by name", as_dict=True)
		result["business"][doctype] = {"count": 1 if meta.issingle else len(rows), "sha256": _digest(rows)}
	for doctype in ("Version", "Comment", "Communication"):
		field = "ref_doctype" if doctype == "Version" else "reference_doctype"
		if not frappe.get_meta(doctype).has_field(field):
			continue
		rows = frappe.get_all(
			doctype,
			filters={field: ["in", BUSINESS_TYPES]},
			fields=["*"],
			order_by="name",
			limit_page_length=0,
		)
		result["business"][doctype] = {"count": len(rows), "sha256": _digest(rows)}
	for doctype in CONFIG_TYPES:
		if not frappe.db.exists("DocType", doctype):
			continue
		meta = frappe.get_meta(doctype)
		if meta.issingle:
			rows = frappe.db.sql(
				"select field,value from tabSingles where doctype=%s order by field", doctype, as_dict=True
			)
		else:
			rows = frappe.db.sql(f"select * from `tab{doctype}` order by name", as_dict=True)
		for row in rows:
			for field, value in row.items():
				if isinstance(value, str) and (matches := OLD_REFERENCE.findall(value)):
					result["persistent_references"].append(
						{
							"doctype": doctype,
							"name": row.get("name", doctype),
							"field": field,
							"references": sorted(set(matches)),
						}
					)
		result["customizations"][doctype] = {"count": len(rows), "sha256": _digest(rows)}
	result["source_patch_log"] = frappe.get_all(
		"Patch Log", filters={"patch": ["like", "an_truck.%"]}, fields=["patch", "skipped"], order_by="patch"
	)
	return result


def compare_business(before, after):
	"""An unexplained changed row, identifier or accounting value is a blocker."""
	if isinstance(before, str):
		before = json.loads(before)
	if isinstance(after, str):
		after = json.loads(after)
	return {
		doctype: {"before": data, "after": after["business"].get(doctype)}
		for doctype, data in before["business"].items()
		if after["business"].get(doctype) != data
	}
