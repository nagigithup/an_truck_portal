# Consolidation architecture and safety boundary

Audit started 2026-11-11 (Asia/Dubai). No production/cloud access is authorized.
No commit, push, existing-site uninstall or source Bench removal is authorized.

## Verified baseline

Bench: `/home/nagi/my-bench`; Python 3.14.3; Node 24.13.0;
Frappe 16.54.0; ERPNext 16.53.0; HRMS 16.53.0.

| App | Local path | Original branch | Local / origin SHA | Original state |
| --- | --- | --- | --- | --- |
| an_truck | /home/nagi/my-bench/apps/an_truck | version-16 | f9cd2a92f8ba68f2f65d907f7ba7b9730ef23f03 | clean, no unpublished commits |
| an_truck_portal | /home/nagi/my-bench/apps/an_truck_portal | version-16 | 56e57ac2bdb1554b7774c914a779275a61198d3f | clean, no unpublished commits |

Remotes were verified and fetched without changing remote branches. Implementation
is on `feature/an-truck-consolidation` in the destination only. Ignored files are
generated dependencies, Python bytecode and lint caches; no unique ignored source
was found. The source repository and its working files are retained unchanged.

## Local sites

| Existing site | Installed apps | AN Truck classification / protection |
| --- | --- | --- |
| dev.localhost | frappe, erpnext, fareej_auction_deposit, talab, pos_next, china_truck, an_truck, an_prints, an_truck_portal, hala, hrms, nagi_attendance, ksa_compliance, medatronics | Both; existing business development site, retained |
| hala-disbursement-test.localhost | frappe, erpnext, hrms, pos_next, hala | Neither; protection unconfirmed, untouched |
| helohala.localhost | frappe, erpnext, pos_next, ksa_compliance, hala | Neither; protection unconfirmed, untouched |
| restaurant.local | frappe, erpnext, restaurant_ops | Neither; protection unconfirmed, untouched |
| talya.localhost | frappe, erpnext, talya, crm, healthcare, whatsapp | Neither; protection unconfirmed, untouched |
| adan.local | Database connection unavailable (MariaDB error 2002) | Unknown; potentially protected, untouched |
| nagi-phase10-staging.localhost | Database connection unavailable (MariaDB error 2002) | Unknown; potentially protected, untouched |
| nagi-v110-fresh.localhost | Database connection unavailable (MariaDB error 2002) | Unknown; potentially protected, untouched |

Names do not imply that a site is disposable. The three unreadable sites and the
required explicit retirement approval block removal from the original Bench.

## Ownership and code layout

Retain the existing `AN Truck` module name and every business DocType/table/name.
The destination owns that module after its explicit metadata migration. Its
controllers live at `an_truck_portal.an_truck.doctype.*`. Existing destination
DocTypes remain in `AN Truck Portal`. Business services retain their existing
logical module names under `an_truck_portal`, including `warranty.*`, costing,
transactions, quotation, parties/search and financial vouchers. Avoid a second
model or a second ledger.

The complete tracked-file/API/test/reference inventory is
[`source-inventory.json`](source-inventory.json). Source metadata contains 17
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

Native `backup --with-files --compress` completed for dev.localhost. Its database,
public/private archives and site configuration were read and integrity-checked;
private copies and SHA-256 manifest are outside Git in
`/home/nagi/my-bench/.consolidation-20261111`. The original site has no encryption
key and zero encrypted `__Auth` rows; preserve that absence rather than invent a key.
Secret/config values are never placed in repository reports.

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
