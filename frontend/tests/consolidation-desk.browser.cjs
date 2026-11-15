// Read-only native Desk/portal smoke; run only on labelled consolidation sites.
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {chromium}=require(process.env.PORTAL_PLAYWRIGHT_PATH||'playwright');
const root=process.env.AN_TRUCK_BENCH_ROOT,site=process.env.AN_TRUCK_SITE,origin=process.env.AN_TRUCK_PORTAL_ORIGIN;
if(!root||!site?.startsWith('an-truck-consolidation-')||!origin)throw Error('Explicit disposable Bench/site/origin required');
(async()=>{
 const data=JSON.parse(execFileSync(root+'/env/bin/python',['-c',`import frappe,json
from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Request
frappe.init(site=${JSON.stringify(site)},sites_path=${JSON.stringify(root+'/sites')})
frappe.connect();frappe.set_user('Administrator')
frappe.local.request=Request(EnvironBuilder(path='/').get_environ());frappe.local.request_ip='127.0.0.1'
from frappe.sessions import Session
session=Session(user='Administrator',user_type='System User')
vehicle=frappe.get_all('Vehicle Master',filters={'specification_template':['is','set']},fields=['name','vin','specification_template'],limit_page_length=1)[0]
invoice=frappe.db.get_value('Sales Invoice',{'docstatus':1},'name')
frappe.db.commit();print(json.dumps({'sid':session.sid,'vehicle':vehicle,'invoice':invoice}));frappe.destroy()`],{cwd:root+'/sites',encoding:'utf8'}));
 const browser=await chromium.launch({headless:true}),context=await browser.newContext({viewport:{width:1440,height:1000}});
 await context.addCookies([{name:'sid',value:data.sid,domain:new URL(origin).hostname,path:'/'}]);
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 try{
  await page.goto(origin+'/app/vehicle-specification-template/'+encodeURIComponent(data.vehicle.specification_template));
  await page.waitForFunction(()=>window.cur_frm?.doctype==='Vehicle Specification Template'&&cur_frm.doc.name);
  const linked=page.locator('.custom-actions button').filter({hasText:/View Linked Vehicles|عرض المركبات المرتبطة/});
  await linked.waitFor();assert.ok(/\(\d+\)/.test(await linked.innerText()));await linked.click();
  const dialog=page.locator('.modal:visible');await dialog.locator('tbody [data-vehicle]').first().waitFor();
  const search=dialog.locator('[data-fieldname="search"] input');await search.fill(data.vehicle.vin);await search.dispatchEvent('change');
  await page.waitForFunction(vin=>{const rows=[...document.querySelectorAll('.modal.show tbody tr')];return rows.length===1&&rows[0].textContent.includes(vin);},data.vehicle.vin);
  await dialog.locator('[data-vehicle]').first().click();
  await page.waitForFunction(vin=>window.cur_frm?.doctype==='Vehicle Master'&&cur_frm.doc.name===vin,data.vehicle.name);
  assert.equal(await page.evaluate(()=>cur_frm.doc.vin),data.vehicle.vin);
  await page.screenshot({path:'/tmp/an-truck-consolidation-desk-vehicle.png',fullPage:true});
  await page.goto(origin+'/app/sales-invoice/'+encodeURIComponent(data.invoice));
  await page.waitForFunction(name=>window.cur_frm?.doctype==='Sales Invoice'&&cur_frm.doc.name===name,data.invoice);
  assert.equal(await page.locator('.modal:visible .msgprint').count(),0,'Invoice must not show permission popup');
  await page.addInitScript(()=>{if(!localStorage.getItem('an-truck-language'))localStorage.setItem('an-truck-language','en');});
  await page.goto(origin+'/an-truck-portal/vehicles');await page.locator('tbody tr').first().waitFor();
  assert.equal(await page.locator('html').getAttribute('dir'),'ltr');
  const alias='an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.get_linked_vehicle_count';
  const legacy=await context.request.get(origin+'/api/method/'+alias,{params:{template:data.vehicle.specification_template}});assert.equal(legacy.status(),200);assert.ok((await legacy.json()).message>0);
  const apiFailures=[];
  const checkResponse=r=>{if(r.url().includes('/api/method/')&&r.status()>=400)apiFailures.push({path:new URL(r.url()).pathname,status:r.status()});};
  page.on('response',checkResponse);
  for(const route of ['/','/spare-parts/items','/spare-parts/stock','/spare-parts/sales','/maintenance-centers','/warranty-dashboard','/warranties','/warranty-claims','/warranty/providers']){
   await page.goto(origin+'/an-truck-portal'+route);await page.locator('.page').waitFor();await page.waitForLoadState('networkidle');
   assert.equal(await page.locator('.page .error').count(),0,'Native route failed: '+route);
  }
  page.off('response',checkResponse);assert.deepEqual(apiFailures,[]);
  await page.goto(origin+'/an-truck-portal/vehicles');await page.locator('tbody tr').first().waitFor();
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>localStorage.setItem('an-truck-language','ar'));await page.reload();await page.locator('tbody tr').first().waitFor();
  assert.equal(await page.locator('html').getAttribute('dir'),'rtl');assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  await page.screenshot({path:'/tmp/an-truck-consolidation-clean-portal-ar.png',fullPage:true});
  await page.locator('.account summary').click();
  const logout=page.waitForResponse(r=>r.url().includes('frappe.handler.web_logout'));
  await page.locator('.account-menu a[href*=web_logout]').click();
  const logoutResponse=await logout;assert.equal(logoutResponse.request().method(),'POST');assert.equal(logoutResponse.status(),200);
  assert.equal((await context.request.get(origin+'/api/method/an_truck_portal.api.dashboard.get_dashboard')).status(),403);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({realDeskTemplateAndLinkedVehicles:'passed',realVehicleNavigationVINUnchanged:'passed',nativeSalesInvoiceWithoutPermissionPopup:'passed',standaloneMainPortal:'passed',liveSparePartsCentersAndWarrantyRoutes:'passed',legacyAPIAliasWithoutSource:'passed',mobileArabicRTL:'passed',nativeLogout:'passed',pageErrors:errors}));
 }catch(e){console.error('Desk state',JSON.stringify(await page.evaluate(()=>({url:location.pathname,form:window.cur_frm?.doctype,name:window.cur_frm?.doc?.name,body:document.body.innerText.slice(-1200)}))));await page.screenshot({path:'/tmp/an-truck-consolidation-desk-failure.png'});throw e;}finally{await context.close();await browser.close();}
})().catch(e=>{console.error(e.name+': '+e.message.split('\n')[0]);process.exitCode=1;});
