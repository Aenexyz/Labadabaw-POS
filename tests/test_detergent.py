"""Owner Reports: laundry detergent tracker (34 loads a gallon) and gallons used per period."""
import asyncio,datetime as dt
from playwright.async_api import async_playwright
from helpers import *
async def main():
  td=dt.date.today()
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    await owner_login(pg);await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#detC h2')
    check('empty tracker offers Add new gallon',await pg.is_visible('#detNew'),True)
    await pg.click('#detNew');await pg.wait_for_selector('#dnf')
    await pg.click('[data-dq][data-step="1"]');await pg.fill('#dnU','4');await pg.click('#dnf button.go');await pg.wait_for_timeout(500)
    check('two gallons, 4 loads already used',await pg.evaluate("[__LT.S.config.detergent.gallons.length,__LT.S.config.detergent.usedBefore]"),[2,4])
    await pg.goto(LOCAL+'#today');await add_order(pg,'500','Ana',loads=10,dryer=3)
    await pg.click('[data-int="Villa"]');await pg.wait_for_selector('#inQ');await pg.fill('#inQ','5');await pg.click('#inf button.go');await pg.wait_for_timeout(400);await pg.keyboard.press('Escape')
    await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#detC .det-bottles');await pg.wait_for_timeout(400)
    figs=await pg.evaluate("[...document.querySelectorAll('#detC .det-bottles figure')].map(f=>+f.dataset.left)")
    check('gallon 1: 34-4-10-5=15 left, gallon 2 full (dryer runs not counted)',figs,[15,34])
    t=await pg.text_content('#detC')
    check('used today: 15 loads = 0.4 gallons','Detergent used today' in t and '0.4 gallons' in t and '15 loads (incl. 5 villa/house)' in t,True)
    check('on hand','49 loads · 1.4 gallons (1 unopened)' in t,True)
    await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#detD .det-bottles');await pg.wait_for_timeout(400);t=await pg.text_content('#detD')
    check('dashboard: gallons on the dashboard',await pg.evaluate("[...document.querySelectorAll('#detD .det-bottles figure')].map(f=>+f.dataset.left)"),[15,34])
    check('dashboard: used today and this week','Detergent used today0.4 gallons' in t and 'Detergent used this week0.4 gallons' in t,True)
    await pg.click('#detD #detFix');await pg.wait_for_selector('#dff');await pg.keyboard.press('Escape');await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#detC .det-bottles')
    # weekly view
    await pg.click('#rpP button[data-v="week"]');await pg.fill('#rpD',td.isoformat());await pg.dispatch_event('#rpD','change');await pg.wait_for_timeout(500)
    check('weekly: gallons used this week','Detergent used this week' in await pg.text_content('#detC') and '0.4 gallons' in await pg.text_content('#detC'),True)
    # use up gallon 1 then add a gallon: empty one dropped
    await pg.goto(LOCAL+'#today');await add_order(pg,'501','Ben',loads=15);await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#detC .det-bottles');await pg.wait_for_timeout(400)
    check('gallon 1 empty, gallon 2 in use',await pg.evaluate("[...document.querySelectorAll('#detC .det-bottles figure')].map(f=>+f.dataset.left)"),[0,34])
    await pg.click('#detNew');await pg.wait_for_selector('#dnf');await pg.click('#dnf button.go');await pg.wait_for_timeout(500)
    check('empty gallon dropped, new one added',await pg.evaluate("[...document.querySelectorAll('#detC .det-bottles figure')].map(f=>+f.dataset.left)"),[34,34])
    # correct count
    await pg.click('#detFix');await pg.wait_for_selector('#dff');await pg.fill('#dfL','20');await pg.fill('#dfN','3');await pg.click('#dff button.go');await pg.wait_for_timeout(500)
    check('corrected: 20 left + 3 unopened',await pg.evaluate("[...document.querySelectorAll('#detC .det-bottles figure')].map(f=>+f.dataset.left)"),[20,34,34,34])
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
