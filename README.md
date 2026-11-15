# AN Truck Portal

Independent AN Truck business application and Vue 3 portal for ERPNext v16.
The consolidated app owns imports/procurement, VIN tracking and costing, vehicle
and spare-parts sales, authorized centers and collections, quotations/printing,
parties/national addresses, warranty and after-sales operations. Its only required
Frappe application is ERPNext; the original `an_truck` Python package is not required.

Requirements: Frappe >=16.54.0 and ERPNext >=16.53.0 (both <17), Python >=3.14
and Node >=24 for the verified Frappe build.
Publication and Cloud protection: [release notes](docs/consolidation/publishing.md).
See [the consolidation architecture and safety boundary](docs/consolidation/architecture.md)
before upgrading a site that still has the original app installed.

- URL: `/an-truck-portal`
- Entry role: `AN Truck Portal User` (System Manager is also allowed)
- Underlying DocType permissions and User Permissions remain authoritative.
- Arabic and English are supported with automatic RTL/LTR.

### Portal design refactor

The existing application and `/an-truck-portal` routes remain in place. The shared
shell uses the navy/gold design system in `frontend/src/theme.css`. Reusable layout,
table and form components live in `frontend/src/components`. English and Arabic
catalogues live in `frontend/src/locales`; `i18n.js` extends the existing `__()`
interface and persists the chosen language locally without reloading forms.

Customers and Suppliers retain their list/detail screens and create/edit popups. Their
permission-checked APIs live in `an_truck_portal.portal_parties`, and save standard ERPNext
parties, linked Contacts and Addresses. Company selection is retained; standard
Customer/Supplier masters are shared, with User Permissions authoritative. Other
document screens retain their existing integrations. The existing search endpoint
delegates to `an_truck_portal.portal_search`; old public methods have explicit
native compatibility aliases while company filtering remains enforced.

The forms show commercial registration only when a supported existing field is
present. Shared Contacts/Addresses must be edited in Desk to avoid changing other
parties unintentionally. Secondary contact channels are preserved. Existing ERPNext
permissions for Customer/Supplier, Contact, Address and linked master data are required;
the portal role alone does not grant business-document access.

Review without publishing assets:

```bash
npm --prefix frontend run build -- --outDir /tmp/an-truck-portal-review-build --emptyOutDir false
PORTAL_BUILD_DIR=/tmp/an-truck-portal-review-build node frontend/tests/portal.browser.cjs
bench --site YOUR_SITE run-tests --module an_truck_portal.tests.test_portal_parties
```

The browser test requires Playwright and Chromium; `PORTAL_PLAYWRIGHT_PATH` can point
to an existing Playwright installation. It uses deterministic API fixtures, checks
both directions and mobile layouts, and writes screenshots to `/tmp`. Backend tests
exercise real ERPNext documents inside rolled-back transactions. Publishing the
normal build output, migrations, committing and deployment are separate steps.

Build and install:

```bash
npm ci --prefix frontend --include=dev
bench build --app an_truck_portal
bench --site YOUR_SITE install-app an_truck_portal
bench --site YOUR_SITE migrate
```

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench --site YOUR_SITE install-app an_truck_portal
```

Existing-site upgrades transfer the `AN Truck` Module Def ownership, retain all
business DocType/table names, and preserve successful historical patch execution.
They do not rerun old cost recalculations or specification archives. Do not
uninstall the original app or remove its Bench checkout until backups, independent
installation, restore/uninstall rehearsal and data checks pass and the site owner
explicitly approves retirement. No production/cloud deployment is implicit.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/an_truck_portal
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit

The installation and approval-gated migration runbook is in
[`docs/consolidation/runbook.md`](docs/consolidation/runbook.md). Generated local
audit inventories, test records and backups are excluded from the published source.
