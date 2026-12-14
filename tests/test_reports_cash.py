"""Reports: cash received (by payment date) with a per-staff breakdown, and a custom date range."""
import asyncio,datetime as dt
from playwright.async_api import async_playwright
from helpers import *
async def main():
  td=dt.date.today()
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg,staff='Ana\nBen')
    await add_order(pg,'900','A',loads=1);await mark_paid(pg,'900')                        # Ana, cash 200
    await switch_user(pg);await pick_staff(pg,'Ben')
    await add_order(pg,'901','B',loads=2);await mark_paid(pg,'901')                        # Ben, cash 400
    await add_order(pg,'902','C',loads=1);await mark_paid(pg,'902',method='BPI')           # Ben, BPI 200
    await owner_login(pg);await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('.rp-cash');await pg.wait_for_timeout(400)
    t=await pg.text_content('.rp-cash')
    check('cash received today',await pg.text_content('.rp-cashbig'),'Cash received today₱600.00')
    check('other methods and total received','MariBank ₱0.00' in t and 'BPI ₱200.00' in t and 'All money received: ₱800.00' in t,True)
    check('cash by staff',await pg.locator('.rp-who').all_text_contents(),['Ben ₱400.00','Ana ₱200.00'])
    # custom dates
    await pg.click('#rpP button[data-v="custom"]');await pg.wait_for_timeout(300)
    check('date range inputs shown, arrows hidden',(await pg.is_visible('#rpF'),await pg.is_visible('#rpT'),await pg.is_visible('#rpPrev')),(True,True,False))
    a=(td-dt.timedelta(days=5)).isoformat()
    await pg.fill('#rpF',a);await pg.dispatch_event('#rpF','change');await pg.fill('#rpT',td.isoformat());await pg.dispatch_event('#rpT','change');await pg.wait_for_timeout(400)
    check('range title shows 6 days','6 days' in await pg.text_content('#rpH'),True)
    check('range totals',await pg.text_content('.rp-big'),'Total sales₱800.00')
    check('range grouped per day',await pg.locator('#rpList .rp-day').count(),1)
    old=(td-dt.timedelta(days=20)).isoformat();await pg.fill('#rpF',old);await pg.dispatch_event('#rpF','change');await pg.fill('#rpT',(td-dt.timedelta(days=18)).isoformat());await pg.dispatch_event('#rpT','change');await pg.wait_for_timeout(400)
    check('empty range',('No sales on these dates' in await pg.text_content('#rpList'),await pg.text_content('.rp-cashbig')),(True,'Cash received in this period₱0.00'))
    await pg.click('#rpQ [data-q="7"]');await pg.wait_for_timeout(400);check('last 7 days button','7 days' in await pg.text_content('#rpH') and await pg.input_value('#rpT')==td.isoformat(),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
