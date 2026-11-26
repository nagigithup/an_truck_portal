# Consolidation setup and local retirement runbook

Status: implementation and isolated verification complete. These instructions do
not authorize changes to existing business sites, Git remotes or Frappe Cloud.
Read [verification.md](verification.md) before proceeding.

## Runtime and build

Use Frappe >=16.54.0, ERPNext >=16.53.0 and Python >=3.14, all within v16.
The only required Frappe app is ERPNext. KSA Compliance remains an optional
integration for its existing Customer Additional Buyer IDs; HRMS and the other
business apps already installed on dev.localhost remain separate applications.

The Vue build is checked into the existing public/frontend location. Rebuild it
when changing frontend source:

```sh
cd /home/nagi/my-bench/apps/an_truck_portal
npm --prefix frontend ci
npm --prefix frontend run build
cd /home/nagi/my-bench
bench build --app an_truck_portal
```

Fresh ERPNext site (use the intended site name; do not recreate existing sites):

```sh
bench --site NEW_SITE install-app an_truck_portal
bench --site NEW_SITE migrate
```

Finish the normal ERPNext setup wizard, select real company/accounts/warehouses,
and assign existing business roles and Company User Permissions deliberately.
There is no sample-data, inventory import or opening-balance installation step.
`tests.consolidation_fixtures` is exclusively for explicitly marked disposable QA
sites and must never be run on a business site.

## Existing dev.localhost: explicit owner approval required

The user explicitly requires review and authorization before source retirement.
No command in this section has been run against the original dev.localhost.
The following exact sequence was rehearsed on the final restored temporary site.
Take a NEW backup immediately before an approved migration; the original verified
backup is dated 20261111_075608 and must not substitute for a current backup after
further business changes.

```sh
cd /home/nagi/my-bench
bench --site dev.localhost backup --with-files --compress
bench --site dev.localhost execute an_truck_portal.consolidation.audit.snapshot
bench --site dev.localhost migrate
bench --site dev.localhost execute an_truck_portal.consolidation.migration.uninstall_inventory
bench --site dev.localhost uninstall-app an_truck --dry-run
```

Capture snapshots privately, compare all business hashes and scheduler histories,
and inspect the deletion inventory. Required conditions: destination owns the
AN Truck module; zero source-owned/custom-placed modules; all 17 retained DocTypes
exist; original job IDs and execution histories are included in the preservation
plan; no unexplained business difference. Dry-run prints “Uninstalled” in this
Frappe version even though it leaves the installed-app list unchanged.

Only after those checks and explicit authorization:

```sh
bench --site dev.localhost uninstall-app an_truck --yes
bench --site dev.localhost migrate
bench --site dev.localhost execute an_truck_portal.consolidation.audit.snapshot
```

The uninstall hook retains original scheduler IDs, logging/stopped/execution
settings and their histories before native scheduler synchronization. It removes
only redundant transition registrations after preserving any of their log links.
No force flag, cost recalculation, specification archival, backfill, GL/SLE update
or document/table rename is required. Review actual rows, not merely counts.
Restart only relevant local services after the approved code/metadata transition.
No shared-cache flush is required beyond native migration cache handling.

## Bench removal: blocked pending all-site verification and separate approval

Do NOT run Bench removal yet. Three existing sites are unreadable at MariaDB
(error 2002): adan.local, nagi-phase10-staging.localhost and
nagi-v110-fresh.localhost. Their installed apps and protection status are unknown.
The original dev.localhost still contains both apps by design.

Before any future removal, inventory EVERY site again, verify protection/backup
status, migrate eligible sites, check pending/running jobs and other app imports,
and confirm no site or running process needs the original package. The original
three Bench queues were empty during this audit; that must be checked again at
retirement time. Never assume a test-looking name is disposable.

Once ALL conditions pass and the owner approves the exact Bench target, use native
`bench remove-app an_truck`, then `bench build --app an_truck_portal`. The build hook
provides the legacy static URL alias from destination public assets after the old
checkout is gone. It does not create an an_truck Python package. Do not manually
remove the checkout or use force options.

## Verification commands and artifacts

Full application tests are authorized only on disposable sites:

```sh
cd /home/nagi/my-bench
bench --site an-truck-consolidation-history.localhost run-tests --app an_truck_portal
cd /home/nagi/an-truck-consolidation-bench
bench --site an-truck-consolidation-clean.localhost run-tests --app an_truck_portal
```

Read BOTH native test phases: the runner can report a successful unit phase after
an integration failure. Final results are 130 integration +15 unit tests per site.
Read the two documented optional/legacy skips on the clean site in the report.

Browser scripts accept AN_TRUCK_BENCH_ROOT, AN_TRUCK_SITE,
AN_TRUCK_PORTAL_ORIGIN and PORTAL_PLAYWRIGHT_PATH. Live scripts can create/delete
uniquely marked QA masters/drafts; use only disposable sites. The provider test
requires a protected local fixture file; never publish its credentials. The real
Desk smoke and provider tests require labelled consolidation sites.

Do not commit, push, merge, deploy to cloud or retire any existing business site
as an implied consequence of following the setup documentation.
