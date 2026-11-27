from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import frappe

from an_truck_portal.consolidation import migration


class TestLegacyAssets(TestCase):
	def setUp(self):
		bench = Path(self.enterContext(TemporaryDirectory()))
		self.public = bench / "apps/an_truck_portal/an_truck_portal/public"
		self.public.mkdir(parents=True)
		self.alias = bench / "sites/assets/an_truck"
		self.alias.parent.mkdir(parents=True)
		self.enterContext(patch.object(frappe, "get_app_path", return_value=str(self.public)))
		self.enterContext(patch.object(migration, "_", side_effect=lambda message: message))
		self.enterContext(patch.object(frappe, "throw", side_effect=frappe.ValidationError))

	def test_preserves_assets_copied_into_managed_bench_directory(self):
		stylesheet = self.alias / "css/an_truck.css"
		stylesheet.parent.mkdir(parents=True)
		stylesheet.write_text("/* historical stylesheet */")

		migration.ensure_legacy_assets()
		migration.ensure_legacy_assets()

		self.assertFalse(self.alias.is_symlink())
		self.assertEqual(stylesheet.read_text(), "/* historical stylesheet */")

	def test_preserves_native_symlink_and_repairs_dangling_alias(self):
		self.alias.symlink_to(self.public.with_name("former-public"), target_is_directory=True)

		migration.ensure_legacy_assets()
		migration.ensure_legacy_assets()

		self.assertTrue(self.alias.is_symlink())
		self.assertEqual(self.alias.resolve(), self.public.resolve())

	def test_does_not_take_over_foreign_symlink_or_file(self):
		other_public = self.public.with_name("other-public")
		other_public.mkdir()
		self.alias.symlink_to(other_public, target_is_directory=True)

		with self.assertRaises(frappe.ValidationError):
			migration.ensure_legacy_assets()
		self.assertEqual(self.alias.resolve(), other_public.resolve())

		self.alias.unlink()
		self.alias.write_text("do not replace")
		with self.assertRaises(frappe.ValidationError):
			migration.ensure_legacy_assets()
		self.assertEqual(self.alias.read_text(), "do not replace")
