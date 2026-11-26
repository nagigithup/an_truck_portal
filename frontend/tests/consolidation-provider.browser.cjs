// Real logins and private-file/branch checks on an explicitly disposable site.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium } = require(process.env.PORTAL_PLAYWRIGHT_PATH || 'playwright');
const origin = process.env.AN_TRUCK_PORTAL_ORIGIN;
const fixturePath = process.env.AN_TRUCK_PROVIDER_FIXTURE;
if (!origin || !fixturePath) throw Error('Set disposable-site origin and protected provider fixture path');
const fixture = JSON.parse(fs.readFileSync(fixturePath));
const api = '/api/method/an_truck_portal.warranty.portal_api.';
(async () => {
 const browser = await chromium.launch({headless:true});
 const contexts=[], pages=[];
 try {
  for (const user of fixture.users) {
   const context=await browser.newContext({viewport:{width:1440,height:1000}});contexts.push(context);
   const login=await context.request.post(origin+'/api/method/login',{form:{usr:user.user,pwd:user.password}});
   assert.equal(login.status(),200,'Native login');
   const page=await context.newPage(),errors=[];pages.push(page);page.on('pageerror',e=>errors.push(e.message));
   await page.goto(origin+'/warranty-provider');
   await page.locator('.wp-shell').waitFor();
   await page.locator('#wp-recent [data-claim]').first().waitFor();
   assert.deepEqual(await page.locator('#wp-recent [data-claim]').evaluateAll(rows=>rows.map(r=>r.dataset.claim)),[user.claim]);
   const other=fixture.users.find(u=>u.user!==user.user);
   const denied=await context.request.get(origin+api+'get_claim',{params:{name:other.claim}});
   assert.equal(denied.status(),403,'Other branch claim must remain private');
   const own=await context.request.get(origin+api+'get_claim',{params:{name:user.claim}});
   assert.equal(own.status(),200);
   const ownText=await own.text();assert.ok(!ownText.includes('CONSOLIDATION PRIVATE COMPANY REVIEW'));
   assert.ok(!ownText.includes('custom_internal_notes'));
   const internal=await context.request.get(origin+'/api/method/an_truck_portal.api.dashboard.get_dashboard');
   assert.equal(internal.status(),403,'Provider-only users cannot read internal financial dashboard');
   await page.locator('[data-view="search"]').click();
   await page.locator('#vin-input').fill(fixture.vin);
   await page.locator('#vin-search-form button').click();
   await page.locator('#warranty-result .wp-panel').waitFor();
   assert.ok((await page.locator('#warranty-result').innerText()).includes(fixture.vin));
   await page.locator('[data-view="claims"]').click();
   await page.locator(`#wp-claims [data-claim="${user.claim}"]`).click();
   await page.locator('#claim-title').waitFor();
   assert.ok(!(await page.locator('#claim-form').innerText()).includes('CONSOLIDATION PRIVATE COMPANY REVIEW'));
   if (user===fixture.users[0]) {
    await page.locator('#document-file').setInputFiles({name:'consolidation-branch-check.png',mimeType:'image/png',buffer:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aSAAAAABJRU5ErkJggg==','base64')});
    const uploaded=page.waitForResponse(r=>r.url().includes('upload_claim_file') || (r.request().postData() || '').includes('upload_claim_file'));
    await page.locator('#upload-document').click();
    const response=await uploaded;if(response.status()!==200) fs.writeFileSync('/tmp/an-truck-consolidation-provider-upload-error.json',await response.text());assert.equal(response.status(),200,'Native private upload');
    const claim=(await response.json()).message;
    fixture.upload=claim.documents[0];
   }
   await page.screenshot({path:`/tmp/an-truck-consolidation-provider-${user===fixture.users[0]?'a':'b'}.png`,fullPage:true});
   await page.setViewportSize({width:390,height:844});
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,'Mobile viewport');
   assert.deepEqual(errors,[]);
  }
  const a=contexts[0],b=contexts[1],file=fixture.upload;
  assert.ok(file.file_id);
  assert.equal((await a.request.get(origin+api+'download_claim_file',{params:{file_id:file.file_id}})).status(),200);
  assert.equal((await b.request.get(origin+api+'download_claim_file',{params:{file_id:file.file_id}})).status(),403);
  assert.equal((await b.request.get(origin+'/private/files/'+encodeURIComponent(file.file_name))).status(),403,'Direct private-file access also respects branch');
  for(const [i,context] of contexts.entries()){const token=await pages[i].evaluate(()=>frappe.csrf_token);assert.equal((await context.request.post(origin+'/api/method/logout',{headers:{'X-Frappe-CSRF-Token':token}})).status(),200);assert.equal((await context.request.get(origin+api+'list_claims')).status(),403);}
  console.log(JSON.stringify({nativeProviderLogins:'passed',providerPortal:'passed',branchIsolation:'passed',exactVIN:'passed',privateUploadDownload:'passed',crossBranchDirectFileDenied:'passed',internalFinancialAccessDenied:'passed',internalNotesHidden:'passed',desktopMobile:'passed',logout:'passed'}));
 } finally {for(const c of contexts)await c.close();await browser.close();}
})().catch(e=>{console.error(e.name+': '+e.message.split('\n')[0]);process.exitCode=1;});
