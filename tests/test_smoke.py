"""Core money rules (mandatory tests 1-4, 7-10) in local mode."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    check('in-app calculation checks',await pg.evaluate("__LT.runChecks().filter(x=>!x[1]).map(x=>x[0])"),[])
    # TEST 1-3 via the form
    check('3 loads = 600',await add_order(pg,'0086',loads=3),'₱600.00')
    check('3 loads + dryer = 650',await add_order(pg,'0087',loads=3,dryer=1),'₱650.00')
    check('3 loads + dryer + 2 detergent + 1 fabcon = 705',await add_order(pg,'0088','Juan Cruz',loads=3,dryer=1,products=[('Laundry Detergent',2),('Fabric Conditioner',1)]),'₱705.00')
    check('2 dryer runs = 3x200 + 2x50 = 700',await add_order(pg,'0090',loads=3,dryer=2),'₱700.00')
    o={x['no']:x for x in await orders(pg)}
    check('TEST 8: 0088 saved exactly',o['0088']['no'],'0088');check('saved unpaid (no payment in form)',o['0088']['status'],'Unpaid');check('dryer count saved',o['0090']['dryer'],2)
    # TEST 4: partial payment from the card
    await pay_part(pg,'0088',500);o={x['no']:x for x in await orders(pg)}
    check('TEST 4: 705 - 500 = 205',o['0088']['bal'],205);check('partially paid',o['0088']['status'],'Partially Paid')
    await mark_paid(pg,'0088');o={x['no']:x for x in await orders(pg)};check('mark paid clears balance',(o['0088']['bal'],o['0088']['status']),(0,'Paid'))
    # TEST 9: duplicate
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0088');check('duplicate warning shown','already used' in await pg.text_content('#numMsg'),True)
    await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("already used")');check('TEST 9: duplicate blocked',True,True);await pg.click('.md [data-close]')
    check('next number suggested',await pg.text_content('#fSug'),'Next: 0091');await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    # TEST 7: price change keeps old orders
    await owner_login(pg)
    check('owner menu groups',await pg.evaluate("[...document.querySelectorAll('.nav a,.nav .sep')].map(a=>a.dataset.h||a.textContent)"),['dashboard','reports','Job orders','today','receivables','payments','records','Manage shop','products','customers','Settings','owner','audit'])
    await pg.goto(LOCAL+'#products');await pg.wait_for_selector('#sList [data-el]');await pg.click('#sList [data-el]')
    await pg.wait_for_selector('#spP');await pg.fill('#spP','220');await pg.click('#spf button.go');await pg.wait_for_timeout(250)
    check('TEST 7: price now 220, old order still 600',(await pg.evaluate("__LT.S.config.pricePerLoad"),await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0086').standardSubtotal")),(220,600))
    # TEST 10: renumber + audit
    oid=await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0088').orderId")
    await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.jo');await pg.click('.jo:has(.jo-no:text-is("0088")) [data-ed]');await pg.wait_for_selector('#eNum');await pg.click('#eNum')
    await pg.wait_for_selector('#cnN');await pg.fill('#cnN','0087');await pg.click('#cnS');await pg.wait_for_timeout(200);check('renumber to a used number is refused','already used' in await pg.text_content('#cnE'),True)
    await pg.fill('#cnN','A-0089');await pg.click('#cnS');await pg.wait_for_timeout(500);await pg.keyboard.press('Escape')
    check('TEST 10: renumbered',await pg.evaluate(f"__LT.S.recent.find(o=>o.orderId==='{oid}').laundryNumber"),'A-0089')
    await pg.goto(LOCAL+'#audit');await pg.wait_for_timeout(400);check('audit has old and new number','"0088"' in await pg.text_content('#auB') and 'A-0089' in await pg.text_content('#auB'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
