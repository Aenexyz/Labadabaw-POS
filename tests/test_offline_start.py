"""The hosted app opens with no internet: the service worker serves the saved page and SDK,
the device stays signed in, and the job orders saved on the device show. Needs a local web server:
   python -m http.server 8765   (from the repo folder)"""
import asyncio,os
from playwright.async_api import async_playwright
from helpers import *
URL='http://localhost:8765/index.html'
SDK='https://www.gstatic.com/firebasejs/12.19.0/'
async def fake(route):
  await route.fulfill(path=os.path.join(HERE,'fake_firebase',route.request.url.rsplit('/',1)[-1]),content_type='text/javascript')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1100,'height':800});pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await ctx.route('**/fonts.*/**',lambda r:r.abort());await ctx.route(SDK+'**',fake)
    await pg.goto(URL);await pg.wait_for_selector('#lg');await pg.fill('#lgE','owner@test.ph');await pg.fill('#lgP','ownerpw');await pg.click('#lg button.go')
    await pg.wait_for_selector('#su');await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff','Ana');await pg.click('#su button.big');await pick_staff(pg,'Ana')
    await add_order(pg,'0500','Rosa',loads=2)
    await pg.wait_for_function("navigator.serviceWorker.controller||navigator.serviceWorker.ready.then(()=>true)")
    await pg.evaluate("navigator.serviceWorker.ready");await pg.wait_for_timeout(500)
    # the real SDK can't be downloaded in this sandbox, so put the stand-in SDK into the app's offline copy
    for n in ['firebase-app.js','firebase-auth.js','firebase-firestore.js']:
      js=open(os.path.join(HERE,'fake_firebase',n)).read()
      await pg.evaluate("([u,t])=>caches.open('labadabaw-v1').then(c=>c.put(u,new Response(t,{headers:{'content-type':'text/javascript'}})))",[SDK+n,js])
    check('page saved for offline',await pg.evaluate("caches.open('labadabaw-v1').then(c=>c.match('./index.html')).then(r=>!!r)"),True)
    await ctx.unroute(SDK+'**');await ctx.set_offline(True)
    await pg.reload();await pg.wait_for_selector('.jo',timeout=15000)
    check('opens offline, still signed in, shows saved job order',await pg.locator('.jo-no:text-is("0500")').count(),1)
    check('offline banner','Offline' in await pg.text_content('#banner'),True)
    check('no page errors',errs,[]);await b.close()
asyncio.run(main())
