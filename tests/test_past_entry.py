"""Owner-only: add a job order for a past date (already picked up / paid), counted in that day's reports."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');check('staff form has no date field',await pg.locator('#fDate').count(),0);await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    past=await pg.evaluate("(()=>{const d=new Date(Date.now()-3*864e5);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()")
    await owner_login(pg);await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.addbig');await pg.click('.addbig');await pg.wait_for_selector('#fDate')
    check('owner sees date, defaults to today',await pg.input_value('#fDate'),await pg.evaluate("(()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()"))
    await pg.fill('#fDate',past);await pg.dispatch_event('#fDate','change');await pg.fill('#fTime','09:30')
    check('past options appear',await pg.is_visible('#fPast'),True)
    await pg.check('#fPPaid');await pg.select_option('#fPM','MariBank')
    await pg.fill('#fNum','0050');await pg.fill('#fName','Lito');await pg.keyboard.press('Escape');await set_step(pg,'[data-loads]',2)
    await pg.click('#bSave');await pg.wait_for_function("location.hash==='#today'");await pg.wait_for_timeout(400)
    o=await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0050')")
    check('saved on the past date',(o['receivedDate'],o['receivedAt'][11:13]!='',o['backdated']),(past,True,True))
    check('already picked up',(o['delivered'],o['deliveredDate']),(True,past))
    check('already paid, payment dated that day',(o['paymentStatus'],await pg.evaluate("__LT.S.payments.find(p=>p.laundryNumber==='0050').paidDate"),await pg.evaluate("__LT.S.payments.find(p=>p.laundryNumber==='0050').paymentMethod")),('Paid',past,'MariBank'))
    check("not in today's job orders",await pg.locator('.jo-no:text-is("0050")').count(),0)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#rpD');await pg.fill('#rpD',past);await pg.dispatch_event('#rpD','change');await pg.wait_for_timeout(500)
    check("counted in that day's report",('Total charges₱400.00' in await pg.text_content('#rpL'),'Total MariBank payments₱400.00' in await pg.text_content('#rpPm')),(True,True))
    await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#kDay');await pg.wait_for_timeout(300);check("today's dashboard unchanged",'Sales₱0.00' in await pg.text_content('#kDay'),True)
    # unpaid past order, then owner marks it paid on an earlier date
    await pg.goto(LOCAL+'#today');await pg.click('.addbig');await pg.wait_for_selector('#fDate');await pg.fill('#fDate',past);await pg.dispatch_event('#fDate','change')
    await pg.uncheck('#fPDel');await pg.fill('#fNum','0051');await pg.click('#bSave');await pg.wait_for_function("location.hash==='#today'");await pg.wait_for_timeout(300)
    check('unpaid, not picked up past order shows in Job Orders',await pg.locator('.jo-no:text-is("0051")').count(),1)
    await pg.click('.jo:has(.jo-no:text-is("0051")) [data-qp]');await pg.wait_for_selector('#qpDate');await pg.fill('#qpDate',past);await pg.click('#qpOk');await pg.wait_for_timeout(400)
    check('owner can date the payment',await pg.evaluate("__LT.S.payments.find(p=>p.laundryNumber==='0051').paidDate"),past)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
