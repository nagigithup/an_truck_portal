"""Installation adds metadata without selecting company/accounting settings."""

from unittest import TestCase
from unittest.mock import patch

from an_truck_portal.patches.v1_0 import add_company_warranty_timezone, setup_financial_vouchers


class TestInstallConfiguration(TestCase):
	def test_timezone_setup_never_reads_or_updates_existing_company_configuration(self):
		with (
			patch.object(add_company_warranty_timezone, "create_custom_fields") as fields,
			patch.object(
				add_company_warranty_timezone.frappe,
				"get_all",
				side_effect=AssertionError("Installation must not infer configuration from business records"),
			),
			patch.object(
				add_company_warranty_timezone.frappe.db,
				"set_value",
				side_effect=AssertionError("Installation must not change Company values"),
			),
		):
			add_company_warranty_timezone.execute()
		self.assertIn("Company", fields.call_args.args[0])

	def test_voucher_setup_preserves_settings_without_choosing_a_company(self):
		with (
			patch.object(setup_financial_vouchers, "create_custom_fields"),
			patch.object(setup_financial_vouchers, "_setup_roles"),
			patch.object(setup_financial_vouchers.frappe.db, "exists", return_value=True),
			patch.object(
				setup_financial_vouchers.frappe.db,
				"get_single_value",
				side_effect=AssertionError("Installation must not infer a voucher-company default"),
			),
			patch.object(
				setup_financial_vouchers.frappe.db,
				"set_single_value",
				side_effect=AssertionError("Installation must not change accounting configuration"),
			),
		):
			setup_financial_vouchers.execute()
