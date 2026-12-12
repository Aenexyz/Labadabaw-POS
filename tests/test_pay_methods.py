"""Mark as paid offers only Cash, MariBank (light orange) and BPI (light red); old methods still add up in reports."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await add_order(pg,'800','Ana',loads=1);await add_order(pg,'801','Ben',loads=1)
    await pg.click('.jo:has(.jo-no:text-is("800")) [data-qp]');await pg.wait_for_selector('#qpOk')
    check('only three methods',await pg.locator('.paygrid button').all_text_contents(),['Cash','MariBank','BPI'])
    bg=lambda v:pg.evaluate(f"getComputedStyle(document.querySelector('.paygrid button[data-v=\"{v}\"]')).backgroundColor")
    check('MariBank light orange',await bg('MariBank'),'rgb(255, 233, 210)')
    check('BPI light red',await bg('BPI'),'rgb(253, 227, 227)')
    await pg.click('.paygrid button[data-v="BPI"]')
    check('reference box for BPI',await pg.is_visible('#qpRef'),True)
    check('selected BPI is darker',await bg('BPI'),'rgb(249, 196, 196)')
    await pg.click('#qpOk');await pg.wait_for_timeout(300)
    await pg.click('.jo:has(.jo-no:text-is("801")) [data-qp]');await pg.wait_for_selector('#qpPart');await pg.click('#qpPart');await pg.wait_for_selector('#pM')
    check('partial payment: same three methods',await pg.locator('#pM button').all_text_contents(),['Cash','MariBank','BPI'])
    await pg.keyboard.press('Escape')
    # an old payment with a method no longer offered still counts
    await pg.evaluate("""(async()=>{const o=__LT.S.recent.find(o=>o.laundryNumber==='801');await __LT.S.store.set('payments/pay_old',{paymentId:'pay_old',orderId:o.orderId,laundryNumber:'801',customerName:'Ben',amount:50,paymentMethod:'GCash',paidAt:new Date().toISOString(),paidDate:o.receivedDate,orderReceivedDate:o.receivedDate,voided:false,recordedBy:'x'})})()""")
    await owner_login(pg);await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#rpPm .kv',state='attached');await pg.wait_for_timeout(400)
    t=await pg.text_content('#rpPm')
    check('report: BPI and old GCash both counted','Total BPI payments₱200.00' in t and 'Total GCash payments₱50.00' in t and 'Total collections₱250.00' in t,True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
