"""Simple Add Laundry form: customer list, new product, one-time item, no payment or contact fields."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg,products=())
    await add_order(pg,'0200','Rosa Lim',loads=1)
    await pg.click('.addbig');await pg.wait_for_selector('#fNum')
    for sel in ['#fInit','#fTel','#fAddr','#fType','#fMethod']: check('form has no '+sel,await pg.locator(sel).count(),0)
    await pg.click('#fDDb');await pg.wait_for_selector('#fDD:not([hidden])');check('customer list opens with saved customers','Rosa Lim' in await pg.text_content('#fDD'),True)
    await pg.locator('#fDD button[data-c]').first.dispatch_event('mousedown');check('picked from list',(await pg.input_value('#fName'),await pg.text_content('#custMsg')),('Rosa Lim','Existing customer.'))
    await pg.fill('#fNum','0201')
    await pg.click('#fNewP');await pg.fill('#npfN','Zonrox');await pg.fill('#npfP','12.50');await pg.click('#npf button.go');await pg.wait_for_timeout(200)
    await pg.click('#fChips [data-p]:has-text("Zonrox")')
    await pg.click('#fChips [data-other]');await pg.locator('#fItems [data-k=name]').fill('Laundry bag');await pg.locator('#fItems [data-k=price]').fill('15')
    check('total 200 + 2x12.50 + 15',await pg.text_content('#sTot'),'₱240.00');await pg.click('#bSave');await pg.wait_for_function("location.hash==='#today'")
    it=await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0201').additionalItems.map(i=>[i.name,i.qty,i.subtotal])")
    check('items saved',it,[['Zonrox',2,25],['Laundry bag',1,15]])
    check('same customer reused',await pg.evaluate("__LT.S.customers.length"),1)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
