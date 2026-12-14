"""Owner: Customers -> search customer -> tap a previous job order -> Mark as unpaid."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await add_order(pg,'0300','Maria Santos',loads=2)
    await mark_paid(pg,'0300')
    check('paid before',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0300').paymentStatus"),'Paid')
    await owner_login(pg);await pg.goto(LOCAL+'#customers');await pg.wait_for_selector('#cQ');await pg.fill('#cQ','maria');await pg.wait_for_timeout(300)
    await pg.click('#cB [data-cid]');await pg.wait_for_selector('.md [data-oid]');await pg.click('.md [data-oid]');await pg.wait_for_selector('#oUnp')
    await pg.click('#oUnp');await pg.wait_for_selector('#askIn');t=await pg.text_content('.ov:last-child .md')
    check('confirm explains what happens','₱400.00' in t and 'voided' in t,True)
    await pg.fill('#askIn','marked paid by mistake');await pg.click('#askOk');await pg.wait_for_timeout(1200)
    o=await pg.evaluate("(({paymentStatus,totalPaid,remainingBalance,open})=>[paymentStatus,totalPaid,remainingBalance,open])(__LT.S.recent.find(o=>o.laundryNumber==='0300'))")
    check('order is unpaid again, back in the open list',o,['Unpaid',0,400,True])
    check('payments kept but voided',await pg.evaluate("__LT.S.payments.filter(p=>p.laundryNumber==='0300').map(p=>[p.voided,p.voidReason])"),[[True,'marked paid by mistake']]*len(await pg.evaluate("__LT.S.payments.filter(p=>p.laundryNumber==='0300')")))
    check('order reopened with Mark paid offered, no Mark as unpaid',(await pg.is_visible('#oQp'),await pg.locator('#oUnp').count()),(True,0))
    check('audit entry',await pg.evaluate("(async()=>{const r=await __LT.S.store.query('audit',{limit:50});return JSON.stringify(r).includes('Job order marked unpaid')})()"),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
