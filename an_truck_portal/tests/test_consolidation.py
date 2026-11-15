"""Runtime ownership, migration safety and independently resolvable interfaces."""

import ast
from pathlib import Path
from unittest.mock import Mock, patch

import frappe
from frappe.model.base_document import get_controller
from frappe.tests import IntegrationTestCase

from an_truck_portal.consolidation import events, migration
from an_truck_portal.consolidation.audit import compare_business, snapshot


class TestConsolidation(IntegrationTestCase):
	def setUp(self):
		super().setUp()
		self.user = frappe.session.user
		frappe.set_user("Administrator")
		frappe.db.savepoint("consolidation_regression")

	def tearDown(self):
		frappe.db.rollback(save_point="consolidation_regression")
		frappe.set_user(self.user)
		super().tearDown()

	def test_native_patch_entrypoints_resolve(self):
		lines = Path(frappe.get_app_path("an_truck_portal", "patches.txt")).read_text().splitlines()
		for line in lines:
			line = line.strip()
			if line and not line.startswith(("#", "[")):
				self.assertTrue(callable(frappe.get_attr(line + ".execute")), line)

	def test_legacy_public_contracts_resolve_to_canonical_callables(self):
		aliases = frappe.get_hooks("override_whitelisted_methods", app_name="an_truck_portal")
		legacy = {key: value for key, value in aliases.items() if key.startswith("an_truck.")}
		self.assertEqual(len(legacy), 55)
		for old, paths in legacy.items():
			target = paths[-1] if isinstance(paths, list) else paths
			method = frappe.get_attr(target)
			self.assertTrue(callable(method), old)
			self.assertTrue(method.__module__.startswith("an_truck_portal."), old)
			self.assertIn(method, frappe.whitelisted, old)

	def test_retained_business_controllers_and_module_are_destination_owned(self):
		self.assertNotIn("an_truck", frappe.get_installed_apps())
		self.assertEqual(frappe.db.get_value("Module Def", "AN Truck", "app_name"), "an_truck_portal")
		for name in migration.retained_doctypes():
			self.assertTrue(get_controller(name).__module__.startswith("an_truck_portal."), name)

	def test_runtime_python_has_no_legacy_root_import(self):
		root = Path(frappe.get_app_path("an_truck_portal"))
		for path in root.rglob("*.py"):
			for node in ast.walk(ast.parse(path.read_text())):
				if isinstance(node, ast.ImportFrom):
					self.assertFalse(
						node.module == "an_truck" or (node.module or "").startswith("an_truck."), str(path)
					)
				elif isinstance(node, ast.Import):
					self.assertFalse(
						any(
							alias.name == "an_truck" or alias.name.startswith("an_truck.")
							for alias in node.names
						),
						str(path),
					)

	def test_prepare_is_rerunnable_and_preserves_business_rows(self):
		before = snapshot()
		migration.prepare()
		migration.prepare()
		self.assertEqual(compare_business(before, snapshot()), {})

	def test_uninstall_guard_stops_before_source_owned_tables_can_be_deleted(self):
		frappe.db.set_value("Module Def", "AN Truck", "app_name", "an_truck", update_modified=False)
		with self.assertRaises(frappe.ValidationError):
			migration.guard_uninstall("an_truck")
		self.assertTrue(frappe.db.exists("DocType", "Vehicle Master"))

	def test_schema_guard_refuses_to_drop_an_unmapped_data_field(self):
		frappe.get_doc(
			{
				"doctype": "DocField",
				"parent": "Vehicle Master",
				"parenttype": "DocType",
				"parentfield": "fields",
				"fieldname": "consolidation_data_loss_probe",
				"fieldtype": "Data",
			}
		).insert(ignore_permissions=True)
		with self.assertRaises(frappe.ValidationError):
			migration.guard_schema_preservation()

	def test_business_events_defer_during_coexistence_and_run_once_after_cutover(self):
		doc = frappe._dict(doctype="Purchase Receipt")
		callback = Mock()
		with (
			patch.object(
				frappe,
				"get_installed_apps",
				return_value=["frappe", "erpnext", "an_truck", "an_truck_portal"],
			),
			patch.object(frappe, "get_attr", return_value=callback),
		):
			events.dispatch(doc, "on_submit")
		callback.assert_not_called()
		with (
			patch.object(frappe, "get_installed_apps", return_value=["frappe", "erpnext", "an_truck_portal"]),
			patch.object(frappe, "get_attr", return_value=callback),
		):
			events.dispatch(doc, "on_submit")
		callback.assert_called_once_with(doc, "on_submit")

	def test_all_native_business_reports_resolve_on_actual_schema(self):
		vin = frappe.db.get_value("Vehicle Warranty", {}, "vin")
		for row in frappe.get_all(
			"Report", filters={"module": "AN Truck", "report_type": "Script Report"}, pluck="name"
		):
			with self.subTest(report=row):
				if row == "Warranty Claim History by VIN" and not vin:
					with self.assertRaises(frappe.DoesNotExistError):
						frappe.get_doc("Report", row).execute_module({"vin": "NO-CONSOLIDATION-WARRANTY"})
					continue
				result = frappe.get_doc("Report", row).execute_module(
					{"vin": vin} if row == "Warranty Claim History by VIN" else {}
				)
				self.assertIsInstance(result[0], list)
				self.assertIsInstance(result[1], list)

	def test_operational_reports_reject_guest_access(self):
		frappe.set_user("Guest")
		for report in (
			"Imported Vehicle Register",
			"Vehicle Import Status",
			"Vehicle Profit & Partner Share",
		):
			with self.subTest(report=report), self.assertRaises(frappe.PermissionError):
				frappe.get_doc("Report", report).execute_module({})

	def test_operational_reports_enforce_company_user_permissions(self):
		company = frappe.db.get_value("Vehicle Master", {}, "company")
		other = frappe.db.get_value("Company", {"name": ["!=", company]}, "name")
		self.assertTrue(other, "Integration context needs two companies")
		email = "consolidation-reports-" + frappe.generate_hash(length=8) + "@example.invalid"
		frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": "Report Scope",
				"send_welcome_email": 0,
				"roles": [{"role": "AN Truck Viewer"}],
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": email,
				"allow": "Company",
				"for_value": other,
				"apply_to_all_doctypes": 1,
			}
		).insert()
		frappe.clear_cache(user=email)
		frappe.set_user(email)
		for report in (
			"Imported Vehicle Register",
			"Vehicle Import Status",
			"Vehicle Profit & Partner Share",
		):
			with self.subTest(report=report):
				rows = frappe.get_doc("Report", report).execute_module({"company": company})[1]
				self.assertEqual(rows, [])

	def test_scheduler_cutover_preserves_original_job_ids_and_full_execution_history(self):
		old_method, canonical = next(iter(migration.LEGACY_JOBS.items()))
		old = frappe.get_doc(
			{
				"doctype": "Scheduled Job Type",
				"method": old_method,
				"frequency": "Hourly",
				"cron_format": "",
				"stopped": 1,
			}
		).insert()
		log = frappe.get_doc(
			{
				"doctype": "Scheduled Job Log",
				"scheduled_job_type": old.name,
				"status": "Complete",
				"details": "Original execution history",
			}
		).insert()
		before = frappe.db.get_value("Scheduled Job Log", log.name, "*", as_dict=True)
		count = frappe.db.count("Scheduled Job Log")
		migration.preserve_scheduler_history()
		migration.preserve_scheduler_history()
		self.assertEqual(frappe.db.get_value("Scheduled Job Type", old.name, "method"), canonical)
		self.assertEqual(frappe.db.get_value("Scheduled Job Type", old.name, "stopped"), 1)
		self.assertEqual(frappe.db.get_value("Scheduled Job Log", log.name, "*", as_dict=True), before)
		self.assertEqual(frappe.db.count("Scheduled Job Log"), count)
		self.assertEqual(
			frappe.db.count("Scheduled Job Type", {"method": canonical, "frequency": "Hourly"}), 1
		)
