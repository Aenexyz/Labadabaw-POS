import asyncio
from playwright.async_api import async_playwright
import os
INDEX='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
CHROME=os.environ.get('CHROME') or None  # path to Chrome/Chromium; None = Playwright's bundled browser
URL=INDEX+'?mode=local'
async def order(pg,num,name,loads,init):
  await pg.goto(URL+'#new');await pg.wait_for_selector('#fNum');await pg.fill('#fNum',num)
  await pg.click('#fType button[data-v=Regular]');await pg.fill('#fName',name);await pg.wait_for_timeout(150)
  dd=pg.locator('#fDD button').first
  if await dd.is_visible(): await dd.dispatch_event('mousedown')
  await pg.fill('#fLoads',str(loads));await pg.fill('#fInit',str(init));await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("Job order saved")');await pg.click('.md [data-close]:has-text("Done")')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=await b.new_page()
    await pg.route('**/fonts.*/**',lambda r:r.abort());await pg.goto(URL);await pg.wait_for_selector('#su')
    await pg.fill('#suName','X');await pg.fill('#suStaff','Ana');await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button');await pg.click('#lkGo');await pg.wait_for_selector('.addbig')
    await order(pg,'100','Maria',2,0); await order(pg,'101','Maria',1,0)
    print('customers',await pg.evaluate("__LT.S.customers.map(c=>c.name)"))
    # backdate order 100 to yesterday (simulates yesterday's drop-off)
    await pg.evaluate("""(()=>{const k='laundry-tracker-local-v1';const d=JSON.parse(localStorage.getItem(k));const y=new Date(Date.now()-864e5);const ys=y.getFullYear()+'-'+String(y.getMonth()+1).padStart(2,'0')+'-'+String(y.getDate()).padStart(2,'0');for(const o of Object.values(d.orders))if(o.laundryNumber==='100'){o.receivedDate=ys;o.receivedAt=y.toISOString()}localStorage.setItem(k,JSON.stringify(d))})()""")
    await pg.reload();await pg.wait_for_selector('.addbig')
    await pg.goto(URL+'#receivables');await pg.wait_for_selector('#aB tr');await pg.click('#aB tr:has-text("100") [data-p]');await pg.wait_for_selector('#qpOk');await pg.click('#qpOk');await pg.wait_for_timeout(600)
    print(await pg.evaluate("__LT.S.recent.map(o=>[o.laundryNumber,o.receivedDate,o.remainingBalance,o.paymentStatus])"))
    await pg.goto(URL+'#dashboard');await pg.wait_for_timeout(500)
    print('today charges/collections:',await pg.text_content('#kFin'))
    print('activity:',await pg.text_content('#dAct'))
    await b.close()
asyncio.run(main())
