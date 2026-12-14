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
    # from Laundry records (All records): a past order whose payment was voided but whose totals still say Paid
    await pg.keyboard.press('Escape');await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.addbig');await add_order(pg,'0301','Lalai',loads=4);await mark_paid(pg,'0301')
    await pg.evaluate("(async()=>{const p=__LT.S.payments.find(p=>p.laundryNumber==='0301');await __LT.S.store.update('payments/'+p._id,{voided:true,voidReason:'x',voidedBy:'Owner',voidedAt:new Date().toISOString()})})()")
    await pg.wait_for_timeout(300);check('out of step: order still says Paid',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0301').paymentStatus"),'Paid')
    await pg.goto(LOCAL+'#records');await pg.wait_for_selector('#rB tr.click');await pg.click('#rB tr.click:has-text("0301")');await pg.wait_for_selector('#oRc');await pg.wait_for_timeout(300)
    check('opening it corrects the totals and says so',('corrected' in await pg.text_content('.ov:last-child .md'),await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0301').paymentStatus")),(True,'Unpaid'))
    await pg.keyboard.press('Escape')
    # Mark as unpaid from All records on a normally paid past order
    await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.addbig');await add_order(pg,'0302','Jay',loads=1);await mark_paid(pg,'0302');await pg.goto(LOCAL+'#records');await pg.wait_for_selector('#rB tr.click')
    await pg.click('#rB tr.click:has-text("0302")');await pg.wait_for_selector('#oUnp');await pg.click('#oUnp');await pg.wait_for_selector('#askIn');await pg.fill('#askIn','wrong');await pg.click('#askOk');await pg.wait_for_timeout(1200)
    check('records: marked unpaid',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0302').paymentStatus"),'Unpaid')
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
