# Consolidation architecture and safety boundary

The unified application is published as `an_truck_portal` on `version-16`.
Publication does not authorize a Cloud migration, source-app uninstall or Bench
removal. Those require a separate per-site ownership and data-preservation review.
Local site inventories and audit exports are deliberately excluded from Git.

## Ownership and code layout

Retain the existing `AN Truck` module name and every business DocType/table/name.
The destination owns that module after its explicit metadata migration. Its
controllers live at `an_truck_portal.an_truck.doctype.*`. Existing destination
DocTypes remain in `AN Truck Portal`. Business services retain their existing
logical module names under `an_truck_portal`, including `warranty.*`, costing,
transactions, quotation, parties/search and financial vouchers. Avoid a second
model or a second ledger.

Source metadata contains 17
DocTypes (including children), 16 reports, two Desk pages, two standard print
formats, three notifications, a workspace and a workspace sidebar. Setup patches
add further roles, custom fields, print formats, permissions and warranty workflow.
The destination adds its existing Center Sales Report and all spare-parts,
pricing, center credit sales, collections, party/address and Vue portal logic.

The source root `api.py` overlaps the destination's `api/` package. Preserve its
public method through the destination API package and delegate to the current
vehicle fields instead of restoring obsolete removed cost/count fieldnames.

## Migration policy

Before model sync, transfer only the standard `AN Truck` Module Def's ownership
and bridge successful source Patch Log entries to their new canonical names.
Do not rerun old vehicle cost recalculation, specification archival, warranty
backfills or transaction mutations on an already migrated site. Fresh installation
explicitly installs all required metadata and permissions; it must not depend on
historical patches having run under another application.

Existing managed metadata retains its document names. Review any stored runtime
method/resource path against the explicit migration mapping. Preserve unrelated
Client/Server Scripts, Custom Fields, Property Setters, Custom DocPerms, workflows,
print designs, settings and business records. Historical quotation snapshots and
invoice addresses remain byte-for-byte unchanged.

The installed Frappe uninstaller resolves owned modules using actual Module Def
`app_name` and `custom=0`. Changing Python directories alone is insufficient.
A destination uninstall guard must reject source removal if any retained module
or DocType remains source-owned. Capture and inspect the native uninstall dry-run
before destructive rehearsal. Never use force-uninstall.

While both apps remain installed, migrated destination document events and jobs
must defer to the existing source hooks, avoiding duplicate stock deductions,
notifications and validations. Existing portal-only hooks remain active. After
source removal the destination runs all business hooks itself. Equivalent
permission checks remain in force throughout the transition.

## Compatibility

Internal imports and frontend calls use destination-owned paths. Explicit native
`override_whitelisted_methods` aliases preserve discovered public old API methods
without importing the old Python package. Existing legacy static asset URLs may
need a destination-owned compatibility asset alias to preserve submitted snapshots.
Neither compatibility mechanism owns business data or requires the source checkout.
Stored scheduler methods are synchronized to destination jobs after cutover.

## Backup and verification

Before any separately approved existing-site migration, create and verify a native
backup including the database, public/private files, site configuration and existing
encryption key. Keep credentials, backups and record inventories outside Git.

Record counts and full-row hashes include VINs, all owned business documents,
sales/purchases/payments, GL/SLE, Bin, serial bundles, attachments and linked audit
histories. Any unexplained difference blocks acceptance. Metadata changes are
tracked separately. Restoring and uninstalling occur only on newly created,
explicitly isolated temporary sites. A separate Bench with its own Python env,
Frappe and ERPNext checkouts is prepared for clean independent installation.

Final acceptance requires fresh installation without the old Python package,
existing-data restore/migration/uninstall rehearsal, repeated migration,
full application regression and browser/permission/print tests. Existing sites
and the original source checkout remain until the user reviews the results and
explicitly authorizes retirement.
