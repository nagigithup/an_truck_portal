"""Rerunnable metadata ownership transfer; never rewrite business transactions."""

from pathlib import Path

import frappe
from frappe import _

APP = "an_truck_portal"
LEGACY = "an_truck"
MODULE = "AN Truck"
LEGACY_JOBS = {
	"an_truck.warranty.tasks.expire_vehicle_warranties": "an_truck_portal.consolidation.events.expire_vehicle_warranties",
	"an_truck.warranty.tasks.send_warranty_expiry_reminders": "an_truck_portal.consolidation.events.send_warranty_expiry_reminders",
}
# Reviewed layout-only reconciliation from the existing business site. Neither
# Section Break nor Column Break stores data in a business table.
REPLACED_LAYOUT_FIELDS = {
	"Warranty Provider": {"contact_section": "column_break_hpnj", "address_section": "column_break_rfyc"}
}


def prepare():
	"""Run before model sync; preserve successful historical patch execution."""
	guard_schema_preservation()
	if LEGACY not in frappe.get_installed_apps():
		preserve_scheduler_history()
	owner = frappe.db.get_value("Module Def", MODULE, ["app_name", "custom"], as_dict=True)
	if owner:
		if owner.custom or owner.app_name not in (APP, LEGACY, None, ""):
			frappe.throw(
				_("AN Truck module ownership conflicts with site customization. Review is required.")
			)
		if owner.app_name != APP:
			frappe.db.set_value("Module Def", MODULE, "app_name", APP, update_modified=False)
	# Standard navigation imports may be skipped when their exported modification
	# time matches the legacy record. Move only the reviewed app association;
	# preserve titles, content, shortcuts and site-specific layout.
	for doctype in ("Workspace", "Workspace Sidebar", "Sidebar"):
		if not frappe.db.exists("DocType", doctype):
			continue
		meta = frappe.get_meta(doctype)
		if meta.has_field("app") or frappe.db.has_column(doctype, "app"):
			for name in frappe.get_all(doctype, filters={"app": LEGACY}, pluck="name"):
				frappe.db.set_value(doctype, name, "app", APP, update_modified=False)
	# Jinja include paths are executable package references, unlike immutable
	# document image URLs. Change only this audited template include prefix.
	for row in frappe.get_all(
		"Print Format", filters={"html": ["like", "%an_truck/print_formats/%"]}, fields=["name", "html"]
	):
		frappe.db.set_value(
			"Print Format",
			row.name,
			"html",
			row.html.replace("an_truck/print_formats/", "an_truck_portal/print_formats/"),
			update_modified=False,
		)
	for row in frappe.get_all(
		"Patch Log", filters={"patch": ["like", LEGACY + ".%"], "skipped": 0}, fields=["patch"]
	):
		canonical = APP + row.patch[len(LEGACY) :]
		if not frappe.db.exists("Patch Log", {"patch": canonical}):
			frappe.get_doc({"doctype": "Patch Log", "patch": canonical, "skipped": 0}).insert(
				ignore_permissions=True
			)
	# Cache rebuilding is native; no DocType, data-table or record rename is used.
	frappe.clear_cache()


def fresh_install_metadata():
	"""Install complete current setup without backfilling/recalculating old records."""
	from importlib import import_module

	metadata = (
		"create_custom_fields_and_roles",
		"extend_unified_transaction_fields",
		"add_vehicle_registration_fields",
		"setup_vehicle_warranty",
		"add_company_warranty_timezone",
		"add_warranty_reporting_indexes",
		"add_warranty_phase6_indexes",
		"add_warranty_phase6_query_indexes",
		"add_national_address_fields",
		"add_vehicle_specification_receipt_field",
		"index_vehicle_specification_links",
		"add_supplier_commercial_registration",
		"add_sale_invoices_print_format",
		"setup_vehicle_quotation",
		"setup_financial_vouchers",
		"restore_anyuan_quotation_design",
	)
	for name in metadata:
		# Existing source-only installations already configured these objects.
		# Do not overwrite their workflow/print/permission customizations on install.
		if not frappe.db.exists("Patch Log", {"patch": f"{LEGACY}.patches.v1_0.{name}", "skipped": 0}):
			import_module(f"{APP}.patches.v1_0.{name}").execute()


def guard_schema_preservation():
	"""Refuse to remove site-added standard fields during metadata synchronization."""
	import json

	root = Path(frappe.get_app_path(APP, "an_truck", "doctype"))
	for path in root.glob("*/*.json"):
		definition = json.loads(path.read_text())
		if not frappe.db.exists("DocType", definition["name"]):
			continue
		retained = {field["fieldname"] for field in definition.get("fields", [])}
		rows = frappe.get_all(
			"DocField", filters={"parent": definition["name"]}, fields=["fieldname", "fieldtype"]
		)
		approved_layouts = REPLACED_LAYOUT_FIELDS.get(definition["name"], {})
		existing = {
			row.fieldname
			for row in rows
			if not (
				row.fieldtype in ("Section Break", "Column Break")
				and row.fieldname in approved_layouts
				and approved_layouts[row.fieldname] in retained
			)
		}
		if existing - retained:
			frappe.throw(
				_(
					"AN Truck contains site-specific standard fields absent from the destination. Review is required."
				)
			)


def retained_doctypes():
	root = Path(frappe.get_app_path(APP, "an_truck", "doctype"))
	import json

	return sorted(json.loads(path.read_text())["name"] for path in root.glob("*/*.json"))


def uninstall_inventory():
	"""A non-empty deletion scope forbids legacy uninstall."""
	from frappe.installer import get_app_owned_modules

	modules = get_app_owned_modules(LEGACY)
	missing = [
		name
		for name in retained_doctypes()
		if not frappe.db.exists("DocType", {"name": name, "module": MODULE})
	]
	return {
		"source_owned_modules": modules,
		"custom_source_placements": frappe.get_all(
			"Module Def", filters={"app_name": LEGACY, "custom": 1}, pluck="name"
		),
		"missing_retained_doctypes": missing,
		"destination_owns_module": frappe.db.get_value("Module Def", MODULE, "app_name") == APP,
		"retained_doctypes": retained_doctypes(),
		"scheduled_jobs_to_retain": [
			{
				"name": row.name,
				"method": row.method,
				"history_count": frappe.db.count("Scheduled Job Log", {"scheduled_job_type": row.name}),
			}
			for row in frappe.get_all(
				"Scheduled Job Type", filters={"method": ["in", list(LEGACY_JOBS)]}, fields=["name", "method"]
			)
		],
	}


def guard_uninstall(app):
	if app != LEGACY:
		return
	scope = uninstall_inventory()
	if (
		scope["source_owned_modules"]
		or scope["missing_retained_doctypes"]
		or scope["custom_source_placements"]
		or not scope["destination_owns_module"]
	):
		frappe.throw(
			_(
				"AN Truck cannot be uninstalled until every retained module and DocType belongs to AN Truck Portal."
			)
		)


def after_uninstall(app):
	if app == LEGACY and LEGACY not in frappe.get_installed_apps():
		from frappe.core.doctype.scheduled_job_type.scheduled_job_type import sync_jobs

		preserve_scheduler_history()
		sync_jobs()
		ensure_legacy_assets()


def preserve_scheduler_history():
	"""Retain legacy job IDs/logs before native sync removes obsolete methods.

	Only the two audited scheduler registrations are consolidated. Existing job
	settings, IDs and historical execution rows remain authoritative. If a new
	wrapper registration already exists during coexistence, move its log links
	before deleting that duplicate through Frappe's native document API.
	"""
	if LEGACY in frappe.get_installed_apps():
		return
	for old_method, canonical in LEGACY_JOBS.items():
		for old in frappe.get_all(
			"Scheduled Job Type", filters={"method": old_method}, fields=["name", "frequency", "cron_format"]
		):
			duplicates = frappe.get_all(
				"Scheduled Job Type",
				filters={"method": canonical},
				pluck="name",
			)
			for name in duplicates:
				log = frappe.qb.DocType("Scheduled Job Log")
				frappe.qb.update(log).set(log.scheduled_job_type, old.name).where(
					log.scheduled_job_type == name
				).run()
				frappe.delete_doc("Scheduled Job Type", name, ignore_permissions=True)
			frappe.db.set_value("Scheduled Job Type", old.name, "method", canonical, update_modified=False)


def ensure_legacy_assets(*args, **kwargs):
	"""Preserve immutable document image/CSS URLs without a legacy Python app."""
	public = Path(frappe.get_app_path(APP, "public")).resolve()
	bench = public.parents[3]
	if (bench / "apps" / LEGACY).exists():
		return  # Never replace an existing app's asset link on the original Bench.
	link = bench / "sites" / "assets" / LEGACY
	if link.is_symlink():
		if link.resolve() == public:
			return
		if link.exists():
			frappe.throw(
				_("The legacy asset path is already owned by another directory. Review is required.")
			)
		link.unlink()  # Only a dangling legacy asset symlink, never an app checkout.
	elif link.is_dir():
		# Managed builds can materialize the alias as a real asset directory.
		# Keep its files, including those referenced by historical documents.
		return
	elif link.exists():
		frappe.throw(_("The legacy asset path is already owned by another directory. Review is required."))
	link.parent.mkdir(parents=True, exist_ok=True)
	link.symlink_to(public, target_is_directory=True)
