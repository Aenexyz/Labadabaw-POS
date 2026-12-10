"""Optional address lives on the customer record (Customers page) and prints on the receipt."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await pg.goto(LOCAL+'#customers');await pg.wait_for_selector('#cQ');check('staff cannot add customers',await pg.locator('#cAdd').count(),0)
    await owner_login(pg);await pg.goto(LOCAL+'#customers');await pg.wait_for_selector('#cAdd');await pg.click('#cAdd');await pg.fill('#cfN','Rosa Lim');await pg.fill('#cfA','12 Mabini St, Brgy. San Roque');await pg.click('#cf button.pri');await pg.wait_for_timeout(250)
    await staff_login(pg,'Ana');await add_order(pg,'0300','Rosa Lim',loads=1)
    await pg.wait_for_function("__LT.S.recent.length===1");check('order copies the address','Mabini' in await pg.evaluate("__LT.S.recent[0].address"),True)
    await pg.click('.jo [data-rc]');await pg.wait_for_selector('.rc');check('receipt shows the address','Mabini' in await pg.text_content('.rc'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
