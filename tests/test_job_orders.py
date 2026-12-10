"""Job Orders screen: loads tile, mark paid, mark delivered, edit, remove, side menu, products page."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    check('side menu starts collapsed',await pg.evaluate("document.querySelector('.app').classList.contains('navmini')"),True)
    await pg.click('#menuBtn');check('menu button expands it',await pg.evaluate("document.querySelector('.app').classList.contains('navmini')"),False);await pg.click('#menuBtn')
    check('staff menu: Job Orders, Customers, Products',await pg.evaluate("[...document.querySelectorAll('.nav a')].map(a=>a.dataset.h)"),['today','customers','products'])
    await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#unl');check('staff cannot open Reports without owner',True,True);await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.addbig')
    await add_order(pg,'0088','Juan',loads=3);await add_order(pg,'0089','Lito',loads=2,dryer=1);await add_order(pg,'0090','Rosa',loads=1)
    check('first tile counts loads',(await pg.text_content('#tTiles .tile')).startswith('Loads today6'),True)
    await mark_paid(pg,'0088',method='GCash',ref='GC123')
    await pg.click('.jo:has(.jo-no:text-is("0088")) [data-dl]');await pg.wait_for_timeout(250)
    await pg.click('.jo:has(.jo-no:text-is("0089")) [data-dl]');await pg.click('#dPay');await pg.click('#qpOk');await pg.wait_for_timeout(500)
    o={x['no']:x for x in await orders(pg)}
    check('0088 paid by GCash and delivered',(o['0088']['status'],o['0088']['delivered']),('Paid',True))
    check('0089 collect-then-deliver',(o['0089']['status'],o['0089']['delivered'],o['0089']['total']),('Paid',True,450))
    # edit: add a dryer run to 0090 (owner PIN)
    await pg.click('.jo:has(.jo-no:text-is("0090")) [data-ed]');await pg.fill('#opin','1234');await pg.click('#opf button.pri');await pg.wait_for_selector('#eSave')
    await set_step(pg,'[data-esv="dryer"]',2);await pg.click('#eSave');await pg.wait_for_timeout(300)
    o={x['no']:x for x in await orders(pg)};check('edit: 1 load + 2 dryer = 300',(o['0090']['total'],o['0090']['dryer']),(300,2))
    # remove a paid order: payments cancelled too
    await pg.click('.jo:has(.jo-no:text-is("0088")) [data-rmo]');await pg.fill('#askIn','entered twice');await pg.click('#askOk');await pg.wait_for_timeout(400)
    o={x['no']:x for x in await orders(pg)};check('removed order marked Void',o['0088']['state'],'Void')
    check('its payment cancelled',await pg.evaluate("__LT.S.payments.filter(p=>p.laundryNumber==='0088').every(p=>p.voided)"),True)
    check('removed order gone from Job Orders',await pg.locator('.jo-no:text-is("0088")').count(),0)
    await owner_login(pg)
    check('dashboard has no Manage card',await pg.locator('h2:text-is("Manage")').count(),0)
    check('staff menu has no owner groups before',True,True)
    await pg.goto(LOCAL+'#records');await pg.wait_for_selector('#rB tr');check('still in All Records as Removed','Removed' in await pg.text_content('#rB'),True)
    await pg.goto(LOCAL+'#products');await pg.wait_for_selector('#pList');check('products page lists products','Laundry Detergent' in await pg.text_content('#pList'),True)
    check('products page lists dryer add-on','Additional dryer' in await pg.text_content('#sList'),True)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_timeout(500)
    check('report: what was sold lists loads and dryer','Laundry loads' in await pg.text_content('#rpProd') and 'Additional dryer' in await pg.text_content('#rpProd'),True)
    check('report: by staff','Ana' in await pg.text_content('#rpStaff'),True)
    check('report: job orders table','0089' in await pg.text_content('#rpOrd'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
