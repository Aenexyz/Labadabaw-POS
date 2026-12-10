"""TEST 5 (next-day payment goes to that day's collections) and TEST 6 (two unpaid orders stay separate)."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await add_order(pg,'100','Maria',loads=2);await add_order(pg,'101','Maria',loads=1)
    check('one customer record for Maria',await pg.evaluate("__LT.S.customers.filter(c=>c.name==='Maria').length"),1)
    await pg.evaluate("""(()=>{const k='laundry-tracker-local-v1';const d=JSON.parse(localStorage.getItem(k));const y=new Date(Date.now()-864e5);const ys=y.getFullYear()+'-'+String(y.getMonth()+1).padStart(2,'0')+'-'+String(y.getDate()).padStart(2,'0');for(const o of Object.values(d.orders))if(o.laundryNumber==='100'){o.receivedDate=ys;o.receivedAt=y.toISOString()}localStorage.setItem(k,JSON.stringify(d))})()""")
    await pg.reload();await pg.wait_for_selector('.jo');await mark_paid(pg,'100')
    o={x['no']:x for x in await orders(pg)}
    check('TEST 6: paying order 100 leaves 101 unpaid',(o['100']['status'],o['101']['status'],o['101']['bal']),('Paid','Unpaid',200))
    await owner_login(pg);await pg.wait_for_timeout(400)
    kd=await pg.text_content('#kDay');check("TEST 5: today's sales exclude yesterday's order",'Sales₱200.00' in kd,True);check("TEST 5: the payment counts in today's collected",'Collected₱400.00' in kd,True)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_timeout(500);check("TEST 5: report lists it as payment for previous orders",'Payments received for previous orders₱400.00' in await pg.text_content('#rpPm'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
