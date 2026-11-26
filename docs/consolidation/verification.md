# AN Truck application consolidation — final local verification

Date: 2026-11-11. Scope: local development and explicitly isolated QA only.

**CONDITIONAL GO — Consolidated but cleanup or verification remains**

Implementation, standalone installation, restored-data migration/uninstall,
permissions, both portals, printing and full app regressions passed. Existing
business-site retirement and original Bench removal await the user's explicit
review/authorization. Three unreadable existing sites also block Bench removal.
No commit, push, cloud deployment or original-site uninstall occurred.

## A. Environment and Git baseline

| Component | Verified value |
| --- | --- |
| Original Bench | /home/nagi/my-bench |
| Independent QA Bench | /home/nagi/an-truck-consolidation-bench |
| Frappe | 16.54.0 |
| ERPNext | 16.53.0 |
| HRMS on original site | 16.53.0; not required on independent site |
| Python / Node | 3.14.3 / 24.13.0 |
| Source branch / original and remote SHA | version-16 / f9cd2a92f8ba68f2f65d907f7ba7b9730ef23f03 |
| Destination original branch / original and remote SHA | version-16 / 56e57ac2bdb1554b7774c914a779275a61198d3f |
| Destination implementation branch | feature/an-truck-consolidation |
| Final implementation commit | None: explicit user instruction prohibits committing until approval |

Verified remotes: source https://github.com/nagigithup/AN-Truck.git;
destination https://github.com/nagigithup/an_truck_portal.git. Both were fetched
safely. Initial tracked trees were clean, with zero unpublished commits. Ignored
files were generated dependencies/caches. No unique ignored source was omitted.
The destination branch is based on the verified remote SHA, with implementation
uncommitted. Original source repository/files/remote remain unchanged.

## B. Consolidation inventory

| Component | Source count | Destination treatment | Verification / remaining issues |
| --- | ---: | --- | --- |
| Tracked source files | 246 | 230 explicitly transferred; remaining 16 packaging/markers/hooks/declarations/translations merged or retained | Complete file disposition in file-transfer.json |
| Business DocTypes | 17 | All retained; destination owns AN Truck module and controllers | All resolve to destination; existing Center Sales Report retained, total 18 |
| Script Reports | 16 | All migrated, original names retained | Native execute checked on real fresh/restored schemas; company and guest restrictions tested |
| Desk Pages | 2 | Warranty dashboard and VIN lookup retained | Paths/APIs migrated; underlying permission tests pass |
| Standard Print Formats | 2 | Both retained plus all existing patch-installed quotation/voucher/invoice formats | PDF/browser checks pass |
| Notifications | 3 | All retained | Definitions and native setup preserved |
| Workspace / Workspace Sidebar | 1 / 1 | Original navigation/content retained; app association migrated | Stored executable app refs eliminated after cutover |
| Source whitelisted APIs | 55 | Canonical destination implementations, 55 explicit old HTTP aliases | Native whitelist/ownership assertions; real legacy HTTP alias works without source package |
| Existing destination APIs | 114 | Retained | All business regressions run |
| Roles / permissions | 7 source roles plus destination roles | 10 AN Truck roles installed independently; standard and Custom DocPerm boundaries retained | Provider, branch, company, document, approval and private-file checks pass |
| Warranty workflow | 1 | Active native Warranty Claim workflow retained | State transitions, diagnosis, provider/internal approval and cost tests pass |
| Custom Fields | 69 base/warranty declarations plus other setup | 116 actual fields on clean installed app/ERP environment | Full field list in independent-install-inventory.json; no duplicate Customer CR source introduced |
| Scheduled jobs | 2 | Canonical wrappers; defer while source installed, active after cutover | Real worker execution passes; original IDs and all 104 execution histories preserved |
| Source tests / destination tests | 93 / 40 | All retained plus 12 consolidation regressions | 145 total tests discovered |
| Business setup / patches | 16 metadata bootstrap routines | Rerunnable ownership patch; bridge 18 successful source patch logs | Old cost recalculation and specification archival not automatically rerun |
| Public/private attachments | Existing file records and archives | Native backup/restore; public assets copied; legacy URL compatibility alias | File rows/hash preserved; upload/download branch isolation tested |
| Translations | Existing Arabic CSV + Vue Arabic/English | Merged; 18 duplicate rows removed; 2 conflicts retain existing portal wording | Both languages, RTL/LTR and responsive UI verified |

Source functionality preserved: import/procurement, VIN/serial tracking, template
revisions and vehicle exceptions, receipt/stock, per-VIN and bulk costs, native
LCV/Stock Reconciliation, sales/delivery, spare parts, Retail/Supply pricing,
center credit sales/returns/collections, Customers/Suppliers/national addresses,
financial vouchers, unified vehicle quotation, warranties/providers/branches/
contracts/coverage, claims/inspection/diagnosis/costs/approvals, certificates,
provider portal, expiry/reminders, historical backfill tools and quality reports.
No parallel inventory/accounting model or ERPNext/Frappe core modification.

Logical business module name AN Truck is intentionally retained. Controllers are
an_truck_portal.an_truck.doctype.*, with services under an_truck_portal.* and
an_truck_portal.warranty.*. Root api.py overlap is resolved by legacy_api.py and
the existing destination api package; public contracts remain intact.

Necessary compatibility fixes found by independent installation: ORM selectors
must not require removed physical Vehicle Master specification columns; native
v16 aggregate queries use supported dict syntax; obsolete report cost/date fields
map to actual current fields; historical warranty preview handles an absent
optional delivery-date extension without guessing dates. The original portal's
GET logout link was incompatible with v16's POST-only native endpoint: both links
now submit native web_logout with CSRF, preserving appearance and translations.

## C. Data preservation

Primary proof uses a NEW final restore named
an-truck-consolidation-history.localhost. Compare restored baseline against final
state after ownership migration, native source uninstall, migration, all tests,
and repeated migration. **Every business table below has identical complete row
hashes**, including names, VINs, links, amounts, outstanding values, quantities,
submitted snapshots and audit records. No business document was renamed/recreated.

| Data category | Before | After | Result |
| --- | ---: | ---: | --- |
| AN Truck Settings | 1 | 1 | Exact full-row hash |
| Vehicle Import File | 15 | 15 | Exact full-row hash |
| Vehicle Master | 32 | 32 | Exact full-row hash |
| Vehicle Specification Template | 4 | 4 | Exact full-row hash |
| Vehicle Technical Specification | 0 | 0 | Exact full-row hash |
| Vehicle Warranty | 1 | 1 | Exact full-row hash |
| Vehicle Warranty Coverage Item | 1 | 1 | Exact full-row hash |
| Warranty Claim Document | 0 | 0 | Exact full-row hash |
| Warranty Claim Part | 0 | 0 | Exact full-row hash |
| Warranty Claim Service | 0 | 0 | Exact full-row hash |
| Warranty Coverage Category | 1 | 1 | Exact full-row hash |
| Warranty Coverage Item | 1 | 1 | Exact full-row hash |
| Warranty Coverage Template | 1 | 1 | Exact full-row hash |
| Warranty Provider | 2 | 2 | Exact full-row hash |
| Warranty Provider Branch | 1 | 1 | Exact full-row hash |
| Warranty Provider Contract | 1 | 1 | Exact full-row hash |
| Warranty Provider User Access | 0 | 0 | Exact full-row hash |
| Center Sales Report | 0 | 0 | Exact full-row hash |
| Warranty Claim | 0 | 0 | Exact full-row hash |
| Quotation | 7 | 7 | Exact full-row hash |
| Quotation Item | 7 | 7 | Exact full-row hash |
| Sales Order | 6 | 6 | Exact full-row hash |
| Sales Order Item | 6 | 6 | Exact full-row hash |
| Sales Invoice | 42 | 42 | Exact full-row hash |
| Sales Invoice Item | 46 | 46 | Exact full-row hash |
| Delivery Note | 7 | 7 | Exact full-row hash |
| Delivery Note Item | 7 | 7 | Exact full-row hash |
| Purchase Order | 13 | 13 | Exact full-row hash |
| Purchase Order Item | 14 | 14 | Exact full-row hash |
| Purchase Receipt | 11 | 11 | Exact full-row hash |
| Purchase Receipt Item | 12 | 12 | Exact full-row hash |
| Purchase Invoice | 5 | 5 | Exact full-row hash |
| Purchase Invoice Item | 5 | 5 | Exact full-row hash |
| Payment Entry | 32 | 32 | Exact full-row hash |
| Payment Entry Reference | 21 | 21 | Exact full-row hash |
| Landed Cost Voucher | 12 | 12 | Exact full-row hash |
| Landed Cost Item | 14 | 14 | Exact full-row hash |
| Stock Reconciliation | 0 | 0 | Exact full-row hash |
| Stock Reconciliation Item | 0 | 0 | Exact full-row hash |
| Stock Entry | 4 | 4 | Exact full-row hash |
| Stock Entry Detail | 4 | 4 | Exact full-row hash |
| GL Entry | 321 | 321 | Exact full-row hash |
| Stock Ledger Entry | 79 | 79 | Exact full-row hash |
| Bin | 10 | 10 | Exact full-row hash |
| Serial No | 32 | 32 | Exact full-row hash |
| Serial and Batch Bundle | 27 | 27 | Exact full-row hash |
| Serial and Batch Entry | 47 | 47 | Exact full-row hash |
| Customer | 19 | 19 | Exact full-row hash |
| Supplier | 15 | 15 | Exact full-row hash |
| Address | 1 | 1 | Exact full-row hash |
| Dynamic Link | 1 | 1 | Exact full-row hash |
| Contact | 17 | 17 | Exact full-row hash |
| Item | 1399 | 1399 | Exact full-row hash |
| Item Price | 2047 | 2047 | Exact full-row hash |
| Price List | 9 | 9 | Exact full-row hash |
| Warehouse | 129 | 129 | Exact full-row hash |
| Company | 23 | 23 | Exact full-row hash |
| File | 24 | 24 | Exact full-row hash |
| Version | 292 | 292 | Exact full-row hash |
| Comment | 176 | 176 | Exact full-row hash |
| Communication | 0 | 0 | Exact full-row hash |
| Workflow Action histories | 10 | 10 | Exact complete rows |
| Source scheduler execution histories | 104 | 104 | Exact complete-row hash; original job IDs retained |

Original dev.localhost business hashes also match its pre-task baseline. It was
not migrated/uninstalled. Working application code/assets in the shared Bench
were updated, with coexistence event guards; the original database is unchanged.

Native database + public/private files + site config backup:
20261111_075608-dev_localhost-{database.sql.gz,files.tgz,private-files.tgz,site_config_backup.json}.
Archives were readable, integrity checked and successfully restored. Private
copies and SHA-256 manifest reside outside Git in
/home/nagi/my-bench/.consolidation-20261111. Original configuration has no
encryption_key and zero encrypted __Auth rows; that absence was preserved.
No backup, DB password, key or site configuration is included in repository files.

Customization reconciliation: all 460 original Custom Fields remain; two idx
positions change under native sync. All 193 Property Setters remain unchanged.
All 593 effective Custom DocPerm rows match. An unrelated auction app's native
migrate hook regenerates five permission-row IDs with identical rights. All
original workflows/states/actions, notifications, email templates and print formats
remain. Only audited quotation Jinja include and navigation app associations move
to the destination. Two existing Warranty Provider layout-only Column Breaks are
retained. Unexpected unmapped standard fields block migration instead of being
silently removed. See customization-decisions.json for decisions.

The original two scheduler registrations retain their IDs, stopped/logging/
last-execution settings and full log rows; only executable method paths change.
Native duplicate transition registrations are removed after retaining their logs.
Historical debug/detail text is preserved. This prevents native sync_jobs from
deleting legacy execution history through ScheduledJobType.on_trash.

## D. Sites, isolation and migration status

| Site | Original apps | Final apps | Backup/data verification | Status |
| --- | --- | --- | --- | --- |
| dev.localhost | Both AN apps + existing apps listed below | Same | Verified native backup; original business hashes unchanged | Existing business development site; retirement awaits approval |
| hala-disbursement-test.localhost | frappe, erpnext, hrms, pos_next, hala | Same | Read-only inventory; no migration | Neither AN app; protection unconfirmed |
| helohala.localhost | frappe, erpnext, pos_next, ksa_compliance, hala | Same | Read-only inventory; no migration | Neither AN app; protection unconfirmed |
| restaurant.local | frappe, erpnext, restaurant_ops | Same | Read-only inventory; no migration | Neither AN app; protection unconfirmed |
| talya.localhost | frappe, erpnext, talya, crm, healthcare, whatsapp | Same | Read-only inventory; no migration | Neither AN app; protection unconfirmed |
| adan.local | Unknown; SQL error 2002 | Untouched | Not established | Protected/ambiguous; blocks Bench removal |
| nagi-phase10-staging.localhost | Unknown; SQL error 2002 | Untouched | Not established | Protected/ambiguous; blocks Bench removal |
| nagi-v110-fresh.localhost | Unknown; SQL error 2002 | Untouched | Not established | Protected/ambiguous; blocks Bench removal |
| an-truck-consolidation-clean.localhost | New frappe + erpnext site | frappe, erpnext, an_truck_portal only | Independent Bench/environment with no source package | Clean install, migration, build, native Desk, both portals, full tests pass |
| an-truck-consolidation-history.localhost | Fresh restore of original 14-app backup | Original apps except an_truck | All business hashes and 104 scheduler histories identical | Final authoritative restore/uninstall/repeated-migration rehearsal passes |
| an-truck-consolidation-rehearsal.localhost | Earlier restore of original backup | Original apps except an_truck | Original business rows intact; UI tests add 10 Versions/13 deletion comments | Superseded QA copy: pre-fix native scheduler sync removed technical logs; final history site proves corrected migration |

Original dev apps: frappe, erpnext, fareej_auction_deposit, talab, pos_next,
china_truck, an_truck, an_prints, an_truck_portal, hala, hrms, nagi_attendance,
ksa_compliance, medatronics. Final restored site has that list minus an_truck.

New QA sites use a dedicated MariaDB data directory/private socket and generated
local admin credentials; original MariaDB users/passwords were not changed.
They use separate Redis instances/databases with scheduler paused and emails muted.
No original DB admin credential was required. No original service restart or
shared-cache flush occurred. QA Company/stock/claim/draft fixtures exist only in
explicitly marked disposable databases, not dev.localhost or cloud.

The final pre-uninstall inventory has zero source-owned modules, zero custom
source placements and all 17 retained DocTypes owned by the destination. Native
uninstall was run without --force and took its own backup. The original Bench
source checkout was deliberately NOT removed.

## E. Test results

| Check | Final result |
| --- | --- |
| Final restored-data site full app suite | 130 integration +15 unit =145 passed; 0 failures/skips |
| Independent clean site full app suite | 130 integration +15 unit =143 passed, 2 explained skips, 0 failures |
| Repeated ownership/migration | Passed; all business hashes and 104 original job histories unchanged |
| All 16 native script reports | Passed against fresh/current schemas; valid VIN required for VIN history |
| Permissions | Guest/unauthorized role, document/Company User Permissions, provider/branch isolation, private files, approvals and rates tested |
| Native costing/accounting | 17 single-truck/bulk integration cases pass, including 10-truck row +SAR5,000 to one unsold VIN, other nine unchanged, GL/valuation/master consistency, cancellation, retry and SAR6,000 subsequent COGS |
| Frontend build | Passed; existing Vite chunk-size advisory only |
| Python lint/format | Ruff clean; 188 files formatted |
| JavaScript syntax | 37 source/test scripts pass node --check |
| Secret/artifact review | 309 changed paths; no site configs, database dumps or known secret patterns |
| Diff whitespace | git diff --check passed |
| Workers/scheduler | Real isolated worker burst and both native scheduled jobs completed; independent realtime service starts |
| Original Bench queues | Read-only audit: long/default/short empty; 0 queued legacy methods |

Clean-site skips are exactly:
- test_customer_commercial_registration_and_national_address_round_trip requires
  optional KSA Compliance Customer Additional Buyer IDs. It passes on restored
  data with the installed addon. No duplicate CR field is invented.
- test_existing_vehicle_without_template_and_vin_immutability requires an actual
  legacy vehicle. It passes on restored data; fresh QA vehicles use templates.

Browser checks (real Playwright/Chromium):
- Customer and Supplier create/edit modals: ERPNext mappings, atomic validation,
  reload, one Address, RTL/LTR, two-column desktop/single-column mobile, fixed
  header/footer; uniquely named QA records cleaned up on temporary copy.
- Four voucher forms, save/edit/reload, language persistence, four print previews
  and PDF downloads: passed.
- Quotation create without VIN, edit reload, native print selection, Arabic mobile
  and actual Desk fields/actions: passed.
- Import-file 14-column list, counts/currencies, search/pagination, Excel template,
  export/import validation and mobile: passed.
- Item catalogs: stock checkbox, truck-only catalog, Arabic/mobile passed; item
  writes deliberately intercepted, with real backend business tests separately.
- Specification modal search/status/pagination/navigation and costing popups:
  passed; dedicated fixture-based cases are explicitly labelled in their scripts.
- Real standalone Desk: native specification form, live linked-vehicle count/modal,
  VIN search, vehicle navigation, submitted Sales Invoice without permission popup,
  real old HTTP alias, live spare-parts/center/warranty routes, bilingual mobile
  main portal and actual Sign out link using native POST/CSRF: passed.
- Provider portal: two real password logins, branch-scoped claims, exact VIN,
  private upload/download, denial of other-branch direct private URLs and internal
  financial dashboard, hidden internal notes, desktop/mobile and logout: passed.
- Built application fixture smoke: existing routes, sidebar, search, pagination,
  language/direction, mobile drawer, read-only and safe error/empty states passed.

Quotation visual/PDF verification: both original supplied model HTML references
were used without saving business records. DONGFENG and H7 PRO share one print
format; each renders two A4 sheets, zero broken images and zero detected clipping/
overlap. Screenshots were visually inspected. Existing multi-item, no-template,
long-terms and immutable snapshot print tests pass. Existing company/bank blanks
and actual commercial charges remain factual; no VAT relabelling or invented data.
Artifacts: /tmp/an-truck-consolidation-quotation/{dongfeng,h7-pro}.pdf,
*-browser-{1,2}.png and visual-checks.json. Browser and backend logs are under
/tmp/an-truck-consolidation-*.log; private config/backups remain outside Git.

## F. Dependency verification

No executable Python root import of an_truck remains in destination source.
Independent environment importlib.find_spec('an_truck') is None, while both portals,
controllers, real alias requests, printing and jobs work. Final restored live
configuration contains zero active legacy package references in audited records.

Remaining references are fully enumerated in remaining-references.json:
- Migrated: imports, internal HTTP calls, controllers, Jinja includes, scheduler
  callbacks, permission and event hooks, asset paths, translations and navigation.
- Intentional compatibility: 55 exact native HTTP aliases; legacy static URL alias
  pointing to destination public assets; old retry-cache prefix to prevent duplicate
  submissions during transition; coexistence/ownership guards and old Patch Logs.
- Historical documentation, schema/index names, module identity and stored
  submitted snapshots are retained. The inner module segment .an_truck is a
  logical module inside the destination, not a legacy root import.
- External API consumers were not contacted; aliases preserve audited HTTP
  contracts. Any external Python importer or old in-flight background payload
  must be reviewed before Bench removal. No such root import was found in other
  current Bench app source; the original queues were empty during this audit.
- Unresolved cleanup blockers: original dev retains both apps pending approval;
  three unreadable sites cannot yet be certified dependency-free.

## G. Local cleanup and approval boundary

Source uninstall is proven only on explicitly isolated restored sites. Existing
business sites and /home/nagi/my-bench/apps/an_truck remain intact. The independent
Bench has never contained the source app. Do not remove the original checkout
while any site is unverified. All original business records are preserved; final
rehearsal also preserves the source scheduler histories exactly.

The user explicitly states: “Do not uninstall an_truck from any existing business
site or remove its local Bench checkout without my explicit confirmation after
reviewing the test results.” This report is the reviewable result for that decision.
A separate approval can authorize dev.localhost migration/uninstall while still
retaining the Bench checkout until the three unknown sites are resolved.

## H. Git review state and changed files

Destination branch: feature/an-truck-consolidation; implementation remains
uncommitted, unstaged and unpushed. HEAD remains the original destination SHA.
The source repository and version-16 remote are untouched. No original Frappe,
ERPNext, HRMS or Medatronics source was modified. No cloud access/deployment.

See changed-files.json for the complete paths, file-transfer.json for every source
file disposition, source-inventory.json/source-hooks.json for the original audit,
and independent-install-inventory.json for actual independent metadata.
Main changes are the migrated an_truck module, warranty/services/transactions,
consolidation guards/audit, hooks/setup/patches, existing API imports/read layers,
public assets/templates, bilingual catalogues, Vue API paths/logout and tests.
No site configs, backups, credentials, node_modules or QA PDF outputs are part of
the change set. See runbook.md for required setup and approval-gated commands.

## I. Final verdict

**CONDITIONAL GO — Consolidated but cleanup or verification remains**

The combined application is independently installable and tested, with an exact
restored-data preservation/uninstall rehearsal. Existing-site retirement requires
explicit owner approval. Original Bench removal additionally requires resolving
all three unreadable sites and rechecking jobs/processes/dependencies at that time.
No permission bypass, force-uninstall or irreversible original-site cleanup was used.
