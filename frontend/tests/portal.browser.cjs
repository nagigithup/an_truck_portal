// Run against an isolated build: PORTAL_BUILD_DIR=/tmp/... node tests/portal.browser.cjs
// The browser exercises real Vue routing/components with deterministic API fixtures.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { chromium } = require(
  process.env.PORTAL_PLAYWRIGHT_PATH || "playwright",
);
const build = process.env.PORTAL_BUILD_DIR;
const sourceMode = process.env.PORTAL_SOURCE === "1";
let devServer;
if (!build && !sourceMode)
  throw Error("Set PORTAL_BUILD_DIR to an isolated Vite build directory");
const doctypes = [
  "Vehicle Import File",
  "Vehicle Master",
  "Customer",
  "Supplier",
  "Purchase Order",
  "Purchase Receipt",
  "Purchase Invoice",
  "Payment Entry",
  "Landed Cost Voucher",
  "Quotation",
  "Sales Order",
  "Sales Invoice",
  "Serial No",
  "Quality Inspection",
];
const saved = [];
const requests = [];
let lookupDelay = 0,
  documentDelay = 0,
  lookupFails = false,
  addedGroup = false;
let failList = false,
  readonly = false,
  empty = false;
function record(dt) {
  const p = dt.toLowerCase();
  return {
    [`${p}_name`]: "Al Noor Motors",
    [`${p}_type`]: "Company",
    [`${p}_group`]: "Commercial",
    ...(dt === "Customer"
      ? { territory: "Dubai" }
      : { country: "United Arab Emirates" }),
    tax_id: "10012345",
    default_currency: "AED",
    disabled: 0,
    [`${p}_details`]: "",
    contact: {
      first_name: "Ali",
      email_id: "ali@example.com",
      mobile_no: "+971501234567",
      phone: "",
    },
    address: {
      country: "United Arab Emirates",
      city: "Dubai",
      address_line1: "Industrial Road",
      address_line2: "",
      pincode: "",
    },
  };
}
function options(dt) {
  const p = dt.toLowerCase();
  return [
    { name: `${p}_name`, label: `${dt} Name`, type: "Data", required: true },
    {
      name: `${p}_type`,
      label: `${dt} Type`,
      type: "Select",
      required: true,
      options: "Company\nIndividual",
    },
    {
      name: `${p}_group`,
      label: `${dt} Group`,
      type: "Link",
      required: true,
      options: `${dt} Group`,
    },
    dt === "Customer"
      ? {
          name: "territory",
          label: "Territory",
          type: "Link",
          required: true,
          options: "Territory",
        }
      : { name: "country", label: "Country", type: "Link", options: "Country" },
    { name: "tax_id", label: "Tax ID", type: "Data" },
    {
      name: "default_currency",
      label: dt === "Supplier" ? "Billing Currency" : "Default Currency",
      type: "Link",
      options: "Currency",
    },
    { name: "disabled", label: "Disabled", type: "Check" },
    {
      name: "custom_commercial_registration_number",
      label: "Commercial Registration Number",
      type: "Data",
    },
    { name: `${p}_details`, label: `${dt} Details`, type: "Text" },
  ];
}
function importWorkspace() {
  const permissions = Object.fromEntries(
    doctypes.map((dt) => [
      dt,
      { read: true, create: true, write: true, submit: true },
    ]),
  );
  const po = {
    name: "PO-2026-00127",
    date: "2026-10-01",
    party: "Eastern Heavy Vehicles",
    currency: "USD",
    amount: 240000,
    total_qty: 3,
    status: "To Receive and Bill",
    docstatus: 1,
    per_received: 33.33,
  };
  const receipt = {
    name: "PR-2026-00054",
    date: "2026-10-03",
    party: "Eastern Heavy Vehicles",
    currency: "USD",
    amount: 80000,
    total_qty: 1,
    status: "To Bill",
    docstatus: 1,
  };
  return {
    import_file: {
      name: "VIF-2026-00009",
      title: "October Tractor Shipment",
      supplier: "Eastern Heavy Vehicles",
      status: "Partially Received",
      supplier_currency: "USD",
      company_currency: "AED",
      modified: "2026-10-05 14:25:00",
    },
    summary: {
      purchase_status: "Partially Received",
      receiving_status: "Partially Received",
      expected: 3,
      received: 1,
      remaining: 2,
      created: 1,
      vins_entered: 1,
      currency: "AED",
      supplier_currency: "USD",
      purchase_value: 240000,
      additional_cost: 12500,
      final_valuation: 305000,
      last_update: "2026-10-05 14:25:00",
    },
    process: [
      ["import_file", "Import File", "complete"],
      ["purchase_order", "Purchase Order", "complete"],
      ["shipping", "Supplier / Shipping", "complete"],
      ["receiving", "Vehicle Receipt", "current"],
      ["vin", "VIN Entry", "complete"],
      ["vehicles", "Vehicle Records", "complete"],
      ["costs", "Import Costs", "complete"],
      ["completed", "Completed", "pending"],
    ].map(([key, label, state]) => ({ key, label, state })),
    purchase: { orders: [po], primary: po },
    receiving: {
      purchase_orders: [po],
      expected: 3,
      received: 1,
      remaining: 2,
    },
    vehicles: [
      {
        name: "VM-TRUCK-001",
        vin: "LZZ1CLVB0RA123456",
        item_code: "TRACTOR-6X4",
        item_name: "6×4 Tractor Head",
        model: "A7 Pro",
        model_year: 2026,
        color: "White",
        supplier: "Eastern Heavy Vehicles",
        purchase_order: po.name,
        purchase_receipt: receipt.name,
        warehouse: "Vehicle Yard - AN",
        vehicle_status: "Available",
        vehicle_master_status: "Created",
        receiving_status: "Received",
        sales_status: "Available",
        purchase_valuation_rate: 292500,
        landed_cost_added: 12500,
        final_valuation_rate: 305000,
        cost_currency: "AED",
        warranty: { name: "VW-001", status: "Active" },
      },
    ],
    costs: {
      total: 12500,
      currency: "AED",
      rows: [
        {
          voucher: "LCV-2026-00018",
          idx: 1,
          description: "Customs",
          expense_account: "Customs Charges - AN",
          amount: 12500,
          account_currency: "AED",
          date: "2026-10-04",
          docstatus: 1,
        },
      ],
    },
    documents: {
      purchase_orders: [po],
      purchase_receipts: [receipt],
      purchase_invoices: [],
      supplier_payments: [],
      landed_cost_vouchers: [
        {
          name: "LCV-2026-00018",
          date: "2026-10-04",
          amount: 12500,
          docstatus: 1,
        },
      ],
      quotations: [],
      sales_orders: [],
      delivery_notes: [],
      sales_invoices: [],
      customer_payments: [],
    },
    activity: [
      {
        type: "landed_cost_vouchers",
        label: "Landed Cost updated",
        document: "LCV-2026-00018",
        timestamp: "2026-10-04 16:00:00",
      },
      {
        type: "purchase_receipts",
        label: "Vehicles received",
        document: receipt.name,
        timestamp: "2026-10-03 10:00:00",
      },
      {
        type: "purchase_orders",
        label: "Purchase Order created",
        document: po.name,
        timestamp: "2026-10-01 09:00:00",
      },
    ],
    permissions,
    next_actions: ["receive_vehicles", "add_import_cost"],
  };
}
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  if (url.pathname.includes("/assets/")) {
    const name = path.basename(url.pathname);
    if (name === "logo.svg") {
      res.setHeader("Content-Type", "image/svg+xml");
      return res.end(
        fs.readFileSync(
          path.join(__dirname, "../../an_truck_portal/public/logo.svg"),
        ),
      );
    }
    if (sourceMode)
      return devServer.middlewares(req, res, () => {
        res.writeHead(404);
        res.end();
      });
    if (!["an-truck-portal.js", "an-truck-portal.css"].includes(name)) {
      res.writeHead(404);
      return res.end();
    }
    res.setHeader(
      "Content-Type",
      name.endsWith(".js") ? "text/javascript" : "text/css",
    );
    const manifestPath = path.join(build, "manifest.json");
    const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, "utf8")) : {};
    const file = name.endsWith(".js") ? manifest["src/main.js"]?.file : manifest["style.css"]?.file;
    return res.end(fs.readFileSync(path.join(build, file || name)));
  }
  if (url.pathname.startsWith("/api/method/")) {
    let body = "";
    for await (const chunk of req) body += chunk;
    const args =
      req.method === "POST"
        ? JSON.parse(body)
        : Object.fromEntries(url.searchParams);
    const method = url.pathname.split(".").at(-1),
      dt = args.doctype || "Customer";
    requests.push(method);
    if (method === "get_party" && documentDelay)
      await new Promise((resolve) => setTimeout(resolve, documentDelay));
    let message;
    if (method === "get_context")
      message = {
        companies: [{ name: "AN Motors" }, { name: "Second Company" }],
        default_company: "AN Motors",
        permissions: Object.fromEntries(
          doctypes.map((dt) => [dt, { read: true, create: !readonly }]),
        ),
      };
    else if (method === "get_dashboard")
      message = {
        cards: [
          "Open Vehicle Import Files",
          "Awaiting VIN Entry",
          "Awaiting Vehicle Master Completion",
          "Vehicles Ready for Sale",
          "Open Sales Orders",
          "Unpaid Customer Invoices",
          "Unpaid Supplier Invoices",
        ].map((label) => ({ label, value: 12, state: "ready" })),
        recent_imports: [],
        vehicles: [],
      };
    else if (method === "get_options")
      message = {
        fields: options(dt),
        create: !readonly,
        linked_permissions: { contact: true, address: true },
      };
    else if (method === "get_supplier_form_options") {
      if (lookupDelay)
        await new Promise((resolve) => setTimeout(resolve, lookupDelay));
      if (lookupFails) {
        res.writeHead(500, { "Content-Type": "application/json" });
        return res.end(
          JSON.stringify({ exc_type: "RuntimeError", exc: "private failure" }),
        );
      }
      message = {
        supplier_groups: (addedGroup
          ? ["Commercial", "New ERPNext Group"]
          : ["Commercial"]
        ).map((value) => ({ value, label: value })),
        countries: ["United Arab Emirates", "Saudi Arabia"].map((value) => ({
          value,
          label: value,
        })),
        currencies: ["AED", "SAR", "USD", "CNY"].map((value) => ({
          value,
          label: value,
        })),
      };
    } else if (method === "link_options")
      message =
        args.field === "territory"
          ? ["Dubai"]
          : args.field.includes("country")
            ? ["United Arab Emirates"]
            : ["Commercial", "AED"];
    else if (method === "list_parties") {
      if (failList) {
        res.writeHead(500, { "Content-Type": "application/json" });
        return res.end(
          JSON.stringify({
            exc: "SECRET STACK TRACE",
            exc_type: "RuntimeError",
          }),
        );
      }
      message = {
        rows: empty
          ? []
          : [
              {
                ...record(dt),
                name: `${dt}-001`,
                phone: "+97141234567",
                can_write: !readonly,
              },
            ],
        has_more: Number(args.page || 1) === 1,
        page: Number(args.page || 1),
      };
    } else if (method === "get_party")
      message = {
        record: record(dt),
        modified: "2026-10-04 12:00:00",
        can_write: !readonly,
        linked_permissions: { contact: true, address: true },
      };
    else if (method === "save_party") {
      assert.equal(req.headers["x-frappe-csrf-token"], "fixture-token");
      saved.push(args);
      message = { name: `${dt}-001` };
    } else if (method === "get_import_workspace") {
      message = importWorkspace();
      if (args.vehicle_import_file === "VIF-NO-PO") {
        message.import_file.name = "VIF-NO-PO";
        message.import_file.title = "New Import Contract";
        message.summary.purchase_status = "Not Started";
        message.purchase = { orders: [], primary: null };
        message.receiving.purchase_orders = [];
        message.documents.purchase_orders = [];
        message.next_actions = ["create_purchase_order"];
      }
    } else if (method === "get_import_form_options")
      message = {
        today: "2026-10-06",
        items: [
          {
            name: "TRACTOR-6X4",
            item_name: "6×4 Tractor Head",
            stock_uom: "Nos",
            has_serial_no: 1,
          },
        ],
        warehouses: [{ name: "Vehicle Yard - AN" }],
        expense_accounts: [
          { name: "Customs Charges - AN", account_currency: "AED" },
        ],
      };
    else if (method === "get_purchase_order_items")
      message = [
        {
          purchase_order_item: "POI-1",
          item_code: "TRACTOR-6X4",
          item_name: "6×4 Tractor Head",
          description: "2026 tractor",
          ordered_qty: 3,
          received_qty: 1,
          remaining_qty: 2,
          qty: 2,
          warehouse: "Vehicle Yard - AN",
          is_vehicle_item: 1,
        },
      ];
    else if (method === "get_vin_summary")
      message = {
        vin: "LZZ1CLVB0RA123456",
        vehicle_master: "VM-TRUCK-001",
        vehicle: "6×4 Tractor Head",
        import_file: "VIF-2026-00009",
        supplier: "Eastern Heavy Vehicles",
        purchase_receipt: "PR-2026-00054",
        vehicle_master_status: "Created",
        receiving_status: "Received",
        sale_status: "Available",
        current_location: "Vehicle Yard - AN",
        vehicle_status: "Available",
      };
    else if (
      [
        "create_purchase_order",
        "create_purchase_receipt",
        "create_landed_cost_voucher",
        "complete_vehicle_information",
      ].includes(method)
    ) {
      assert.equal(req.headers["x-frappe-csrf-token"], "fixture-token");
      message = { name: "CREATED-001", docstatus: 1 };
    } else if (method === "search")
      message = [
        { doctype: "Customer", name: "Customer-001", label: "Al Noor Motors" },
        { doctype: "Supplier", name: "Supplier-001", label: "Supplier Motors" },
      ];
    else if (method === "list_records")
      message = { rows: [{ name: "EXISTING-001", chassis_number: "EXISTING-001", status: "Draft" }] };
    else if (method === "get_record")
      message = {
        record: { name: args.name, vin: "VIN123456789" },
        desk_url: "/app",
      };
    else {
      res.writeHead(404);
      return res.end();
    }
    res.setHeader("Content-Type", "application/json");
    return res.end(JSON.stringify({ message }));
  }
  res.setHeader("Content-Type", "text/html");
  res.end(
    `<!doctype html><html lang="en" dir="ltr"><head><meta name="viewport" content="width=device-width,initial-scale=1">${sourceMode ? "" : '<link rel="stylesheet" href="/assets/an_truck_portal/frontend/an-truck-portal.css">'}</head><body><div id="an-truck-portal"></div><script>window.anTruckBoot=${JSON.stringify({ allowed: true, full_name: "Portal Tester", csrf_token: "fixture-token", lang: "en", portal_language: "en" })}</script><script type="module" src="/assets/an_truck_portal/frontend/${sourceMode ? "src/main.js" : "an-truck-portal.js"}"></script></body></html>`,
  );
});
(async () => {
  if (sourceMode) {
    process.chdir(path.resolve(__dirname, ".."));
    const { createServer } =
      await import("../node_modules/vite/dist/node/index.js");
    devServer = await createServer({
      root: path.resolve(__dirname, ".."),
      cacheDir: fs.mkdtempSync("/tmp/an-truck-vite-preview-"),
      server: { middlewareMode: true, hmr: false, watch: null },
    });
  }
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const origin = `http://127.0.0.1:${server.address().port}`,
    browser = await chromium.launch({ headless: true }),
    page = await browser.newPage({ viewport: { width: 1440, height: 1000 } }),
    errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  async function goto(route) {
    await page.goto(`${origin}/an-truck-portal${route}`);
    await page.locator(".page").waitFor();
  }
  async function noOverflow() {
    assert.equal(
      await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      ),
      false,
    );
  }
  try {
    await goto("/");
    await page.locator(".metric").last().waitFor();
    assert.equal(await page.locator(".metric").count(), 7);
    assert.equal(await page.locator(".nav-active").count(), 1);
    await page.screenshot({
      path: "/tmp/an-truck-portal-dashboard-en.png",
      fullPage: true,
    });
    await page.getByRole("button", { name: "Language", exact: true }).click();
    assert.equal(await page.locator("html").getAttribute("dir"), "rtl");
    assert.equal((await page.locator(".sidebar").boundingBox()).x, 1440 - 254);
    await noOverflow();
    await page.screenshot({
      path: "/tmp/an-truck-portal-dashboard-ar.png",
      fullPage: true,
    });
    await page.getByRole("button", { name: "اللغة", exact: true }).click();
    await goto("/customers");
    await page
      .getByRole("link", { name: "Al Noor Motors", exact: true })
      .waitFor();
    await page.getByRole("button", { name: "Next", exact: true }).click();
    await page.getByText("Page 2", { exact: true }).waitFor();
    await page
      .getByRole("searchbox", { name: "Search", exact: true })
      .fill("Noor");
    await page.getByText("Page 1", { exact: true }).waitFor();
    // Create/edit national-address modals are exercised by customer-address.browser.cjs.
    for (const route of [
      "/import-files",
      "/vehicles",
      "/purchase-orders",
      "/purchase-receipts",
      "/purchase-invoices",
      "/supplier-payments",
      "/landed-costs",
      "/quotations",
      "/sales-orders",
      "/sales-invoices",
      "/customer-payments",
      "/serials",
      "/inspections",
    ]) {
      await goto(route);
      await page.getByText("EXISTING-001", { exact: true }).first().waitFor();
    }
    await page.setViewportSize({ width: 1920, height: 1080 });
    await goto("/import-files/VIF-2026-00009");
    await page.getByText("October Tractor Shipment", { exact: true }).waitFor();
    await page.screenshot({
      path: "/tmp/an-truck-import-workspace-en.png",
      fullPage: true,
    });
    await page.getByRole("button", { name: "Language", exact: true }).click();
    assert.equal(await page.locator("html").getAttribute("dir"), "rtl");
    await page.screenshot({
      path: "/tmp/an-truck-import-workspace-ar.png",
      fullPage: true,
    });
    await page.getByRole("button", { name: "اللغة", exact: true }).click();
    // Native receipt, quotation and costing popups have dedicated live-site tests.
    await goto("/customers");
    await page
      .getByRole("searchbox", {
        name: "Search VIN, file, supplier, customer...",
      })
      .fill("Noor");
    await page
      .locator(".search-results")
      .getByRole("link", { name: /Al Noor Motors/ })
      .click();
    await page.waitForURL(/customers\/Customer-001$/);
    failList = true;
    await goto("/customers");
    await page
      .getByText("Something went wrong. Please try again.", { exact: true })
      .waitFor();
    assert.equal(await page.getByText("SECRET STACK TRACE").count(), 0);
    failList = false;
    empty = true;
    await page.getByRole("button", { name: "Retry", exact: true }).click();
    await page.getByText("No customers found.", { exact: true }).waitFor();
    empty = false;
    readonly = true;
    await goto("/customers");
    await page
      .getByRole("link", { name: "Al Noor Motors", exact: true })
      .waitFor();
    assert.equal(
      await page.getByRole("link", { name: "Edit", exact: true }).count(),
      0,
    );
    await goto("/customers/Customer-001?edit=1");
    assert.equal(await page.getByLabel("Customer Name").isDisabled(), true);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByRole("button", { name: "Language", exact: true }).click();
    await noOverflow();
    await page
      .getByRole("button", { name: "فتح القائمة", exact: true })
      .click();
    assert.equal(
      await page
        .locator(".sidebar")
        .evaluate((el) => getComputedStyle(el).visibility),
      "visible",
    );
    await page.keyboard.press("Escape");
    assert.equal(
      await page
        .locator(".sidebar")
        .evaluate((el) => getComputedStyle(el).visibility),
      "hidden",
    );
    await page.screenshot({
      path: "/tmp/an-truck-portal-mobile-ar.png",
      fullPage: true,
    });
    await goto("/customers");
    await page.getByRole("table").waitFor();
    await noOverflow();
    assert.deepEqual(errors, []);
    console.log("PASS: built application dashboard, RTL/LTR, mobile drawer, existing list routes, search, pagination, read-only permissions and safe error/empty states.");
  } finally {
    await browser.close();
    await devServer?.close();
    server.close();
  }
})().catch((error) => {
  console.error(error);
  server.close();
  devServer?.close();
  process.exitCode = 1;
});
