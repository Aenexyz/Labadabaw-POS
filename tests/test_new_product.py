"""Simple Add Laundry form + products and stock (owner adds products and stock; job orders use stock up)."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg,products=())
    await add_order(pg,'0200','Rosa Lim',loads=1)
    await pg.click('.addbig');await pg.wait_for_selector('#fNum')
    for sel in ['#fInit','#fTel','#fAddr','#fType','#fMethod','#fRem','#fNoteB']: check('form has no '+sel,await pg.locator(sel).count(),0)
    check('staff cannot add products from the form',await pg.locator('#fNewP').count(),0)
    await pg.click('#fDDb');await pg.wait_for_selector('#fDD:not([hidden])');check('customer list opens with saved customers','Rosa Lim' in await pg.text_content('#fDD'),True)
    await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    # owner adds a product with stock
    await owner_login(pg);await pg.goto(LOCAL+'#products');await pg.wait_for_selector('#pAdd');await pg.click('#pAdd')
    await pg.fill('#npfN','Zonrox');await pg.fill('#npfP','12.50');await pg.fill('#npfS','10');await pg.click('#npf button.go');await pg.wait_for_timeout(250)
    check('product saved with stock',await pg.evaluate("__LT.S.products.map(p=>[p.productName,p.defaultPrice,p.stock])"),[['Zonrox',12.5,10]])
    # staff uses 2 on an order
    await staff_login(pg,'Ana')
    await pg.goto(LOCAL+'#products');await pg.wait_for_selector('#pList');check('staff products page is view-only',(await pg.locator('#pAdd').count(),await pg.locator('#pList [data-ep]').count()),(0,0))
    check('staff sees stock','10' in await pg.text_content('#pList'),True)
    await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.addbig')
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0201')
    check('chip shows stock left','10 left' in await pg.text_content('#fChips'),True)
    await pg.click('#fChips [data-p]:has-text("Zonrox")');await pg.click('#fChips [data-p]:has-text("Zonrox")')
    await pg.click('#fChips [data-other]');await pg.locator('#fItems [data-k=name]').fill('Laundry bag');await pg.locator('#fItems [data-k=price]').fill('15')
    check('total 200 + 2x12.50 + 15',await pg.text_content('#sTot'),'₱240.00');await pg.click('#bSave');await pg.wait_for_function("location.hash==='#today'");await pg.wait_for_timeout(250)
    check('items saved',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0201').additionalItems.map(i=>[i.name,i.qty,i.subtotal])"),[['Zonrox',2,25],['Laundry bag',1,15]])
    check('stock went down 10 -> 8',await pg.evaluate("__LT.S.products[0].stock"),8)
    # remove the order (owner) -> stock back
    await pg.click('.jo:has(.jo-no:text-is("0201")) [data-rmo]');await pg.fill('#opin','1234');await pg.click('#opf button.pri');await pg.wait_for_selector('#askIn');await pg.fill('#askIn','test');await pg.click('#askOk');await pg.wait_for_timeout(300)
    check('removing the order puts stock back',await pg.evaluate("__LT.S.products[0].stock"),10)
    # owner receives stock
    await pg.goto(LOCAL+'#products');await pg.wait_for_selector('#pList [data-rs]');await pg.click('#pList [data-rs]');await pg.fill('#rsQ','5');await pg.click('#rsf button.go');await pg.wait_for_timeout(250)
    check('+ Stock adds 5',await pg.evaluate("__LT.S.products[0].stock"),15)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
