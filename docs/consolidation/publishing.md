# Unified application publication

Approved 2026-11-15 for Git publication only:
`https://github.com/nagigithup/an_truck_portal.git`, branch `version-16`.

## Included application

The destination owns all 17 transferred business DocTypes, 16 reports, Desk
pages/navigation, warranty workflow/provider portal, transaction/stock services,
quotations and print formats, alongside its original Vue portal, spare-parts
pricing/sales, center credit sales/collections and standard receipt/payment APIs.
Recent fixes include durable duplicate-request protection, serial-specific native
Stock Reconciliation cost tracking, optional KSA print compatibility and locked
production frontend dependency installation.

Only ERPNext is a required Frappe app. Legacy HTTP method/static-asset aliases
preserve existing integrations and document resources without importing or
installing an `an_truck` Python package. Coexistence guards prevent duplicate
business hooks while an existing site still has both applications installed.

## Cloud tax and accounting protection

Existing Cloud tax/account/company settings are authoritative. The local test tax
configuration is not a deployment blocker and is not included in the publication.
No tax template, Account, Company record, selling/buying accounting setting or
historical invoice is exported as a fixture or rewritten by installation.
The only fixture is additive Custom Field metadata.

Installation adds the warranty timezone and financial-voucher configuration fields
without selecting their values. Existing values, including empty values, remain
unchanged. A fresh site's administrator explicitly chooses missing app settings;
no script infers them from test vehicles or a default company. Native ERPNext
pricing/tax calculations continue to use the actual company-selected templates.

The normalizer patch changes only the known supplied optional invoice Print Format,
not invoices or their accounting data. Other metadata patches install app fields,
indexes, roles/workflows and presentation. Historical cost/specification backfills
are not registered for automatic execution. There is no automatic source-app
uninstall, cancellation, tax correction or historical transaction reclassification.

## Source-only packaging

Keep frontend source and `frontend/package-lock.json`; do not commit built JS/CSS,
the generated frontend manifest, dependencies, caches, database/files backups,
site configuration, credentials or local audit inventories/record exports.
The supported build generates `an_truck_portal/public/frontend/` and its manifest.
Existing local compiled assets remain available but are ignored by Git.

## Verification and deployment boundary

The independent installation was verified on clean Frappe 16.56.0 / ERPNext 16.54.0,
Python 3.14.3 / Node 24.13.0 without the original package. Complete metadata,
runtime imports, permissions, native scheduled jobs, production install/build and
focused print/PDF checks passed. Earlier accounting/stock/warranty and real
concurrency regressions also passed; publication does not repeat the consolidation
or create sample transactions.

Install configuration guards additionally verify that the metadata setup cannot
infer or write company settings. Final publication checks: 25 focused tests passed (12 consolidation, 7 request
safety, 4 invoice printing and 2 install-configuration guards). Ruff check and
format passed for 195 Python files. All 230 source transfer destinations were
accounted for, with only a local design audit excluded. A staged-source-only export
installed production dependencies and built its frontend successfully without
checked-in assets. The runtime check resolved 170 non-test modules and 61 hook paths
while rejecting imports from the original root package. Secret/artifact scanning
found no prohibited indexed files. The changed-file list is reported with the Git
SHA rather than stored as generated database audit exports in the repository.

No Cloud deployment is authorized by this publication. Before a future migration,
verify the actual target site's module ownership, installed apps/dependencies,
backups and business-record preservation. Keep the existing correct Cloud tax
configuration and submitted transactions. Do not automatically uninstall the old
app or delete its repository. See the [runbook](runbook.md).
