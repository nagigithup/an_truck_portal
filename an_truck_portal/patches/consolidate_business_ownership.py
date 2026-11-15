"""Native Frappe patch entry point for the idempotent ownership preparation."""

from an_truck_portal.consolidation.migration import prepare


def execute():
	prepare()
