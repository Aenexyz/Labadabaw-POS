"""Firebase mode: if the rules refuse some lists (old rules, or new rules still updating), the app says so and
re-opens those lists by itself once the rules allow them, with no reload."""
import asyncio,os
from playwright.async_api import async_playwright
from helpers import *
async def fake(route):
  await route.fulfill(path=os.path.join(HERE,'fake_firebase',route.request.url.rsplit('/',1)[-1]),content_type='text/javascript')
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await pg.add_init_script("window.__denyRead=JSON.parse(sessionStorage.deny||'[]')")
    await pg.route('https://www.gstatic.com/firebasejs/**',fake);await pg.goto(INDEX)
    await pg.wait_for_selector('#lg');await pg.fill('#lgE','owner@test.ph');await pg.fill('#lgP','ownerpw');await pg.click('#lg button.go');await pg.wait_for_selector('#su')
    await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff','Ana');await pg.click('#su button.big');await pick_staff(pg,'Ana')
    await add_order(pg,'0300','Juan',loads=1)
    await pg.evaluate("sessionStorage.deny=JSON.stringify(['orders','closings'])");await pg.reload()
    await pg.wait_for_selector('.banner:has-text("Firebase refused")');t=await pg.text_content('.banner:has-text("Firebase refused")')
    check('banner names every refused list',all(k in t for k in ('recent','open','pending','closings')),True)
    check('banner says how to fix','firestore.rules' in t and 'every 20 seconds' in t,True)
    await pg.evaluate("window.__denyRead=[]")   # rules published
    await pg.wait_for_selector('.jo:has(.jo-no:text-is("0300"))',timeout=30000)
    check('lists come back by themselves',True,True)
    await pg.wait_for_timeout(500);check('banner cleared',await pg.locator('.banner:has-text("Firebase refused")').count(),0)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
