# Unified application installation and migration runbook

Git publication and site deployment are separate actions. Publishing this source
never authorizes an existing-site migration, app retirement or Cloud deployment.
Read [publication and configuration protection](publishing.md) first.

## Runtime and build

Use Frappe >=16.54,<17, ERPNext >=16.53,<17, Python >=3.14 and Node >=24 for the
verified Frappe revision. ERPNext is the only required Frappe app; KSA Compliance
is optional. No custom system daemon, OS cron or custom queue is required.

The frontend output and manifest are generated, not checked into Git. Keep the
frontend source and lockfile. Normal Bench app dependency installation runs the
root postinstall with `npm --prefix frontend ci --include=dev`.

```sh
# From the Bench directory, after installing app dependencies:
bench build --app an_truck_portal
```

## Future Cloud installation — requires separate deployment authorization

1. Use a private Bench Group with compatible v16 runtime dependencies.
2. Add `https://github.com/nagigithup/an_truck_portal.git`, branch `version-16`,
   through Bench Group → Apps → Add App. Select Deploy and Update for the intended
   staging site. Do not install or remove any application on another site.
3. On a fresh ERPNext site, Site → Apps → Install App → `an_truck_portal`.
   An existing portal installation uses the normal managed update/migration.
4. The managed build/migration normally handles the following equivalent steps.
   Use SSH commands only when a corresponding manual action is necessary:

```sh
# Fresh ERPNext site only; never reinstall an existing portal:
bench --site TARGET_SITE install-app an_truck_portal

# Normal source update:
bench --site TARGET_SITE migrate
bench build --app an_truck_portal
bench --site TARGET_SITE clear-cache
bench --site TARGET_SITE clear-website-cache
bench --site TARGET_SITE scheduler status --format json
```

5. Verify both canonical Hourly warranty jobs produce Complete logs using the
   normal managed scheduler/default workers. Resume an intentionally paused site
   only after its deployment review; do not start a Bench-wide scheduler to fix a
   site-scoped issue.
6. Preserve existing tax/account/company settings. This app does not provide a
   production tax configuration. On a genuinely fresh site, its administrator
   chooses missing warranty timezone and financial voucher company explicitly.
   Existing correctly configured Cloud values are retained, not copied from local.
7. Verify Desk, both portals, role/company/provider isolation, native stock and
   accounting flows and actual PDF rendering on the target staging image.

Official Cloud flow: https://docs.frappe.io/cloud/installing-an-app.

## Existing sites with the original app

Before any separately approved migration, inspect actual Module Def ownership,
installed dependencies and Frappe uninstall hooks/deletion scope. Create and verify
a complete database/public/private/configuration/encryption-key backup. Compare
VINs, accounting/stock, attachments and document links before and after an isolated
migration rehearsal. Preserve unrelated site scripts, permissions and metadata.

The additive ownership migration retains existing business DocType/table names,
bridges successful historical patches and preserves scheduled-job identities/logs.
Coexistence hooks defer to the old app to prevent duplicate business events. No
installer automatically uninstalls it, removes its Bench checkout, rewrites tax
configuration or reruns historical cost/specification backfills.

Do not uninstall the source app without a separate per-site approval and verified
retained metadata/data. Never force-uninstall. Bench removal additionally requires
checking every site's dependencies. Do not delete the original GitHub repository.

## Focused verification

Run integration tests only on an explicitly authorized development/disposable site:

```sh
bench --site TEST_SITE run-tests --module an_truck_portal.tests.test_install_configuration
bench --site TEST_SITE run-tests --module an_truck_portal.tests.test_consolidation
bench --site TEST_SITE run-tests --module an_truck_portal.tests.test_request_safety
bench --site TEST_SITE run-tests --module an_truck_portal.tests.test_sale_invoice_print
```

Tests may prepare rollback-only data; live browser fixtures can create labelled
QA records and are for disposable sites only. Never call
`tests.consolidation_fixtures` on a business site. Do not ship generated QA output,
private fixture credentials, local audit inventories, site configurations or backups.
