import asyncio
from playwright.async_api import async_playwright
import os
INDEX='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
CHROME=os.environ.get('CHROME') or None  # path to Chrome/Chromium; None = Playwright's bundled browser
URL=INDEX+'?mode=local'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/fonts.*/**',lambda r:r.abort());await pg.goto(URL);await pg.wait_for_selector('#su')
    await pg.fill('#suName','S');await pg.fill('#suStaff','Ana');await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button');await pg.click('#lkGo')
    # order with new regular customer + address
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0200');await pg.click('#fType button[data-v=Regular]');await pg.fill('#fName','Rosa Lim');await pg.fill('#fAddr','12 Mabini St, Brgy. San Roque, Marikina');await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("saved")');await pg.click('.md [data-close]:has-text("Done")')
    # walk-in with no address
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0201');await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("saved")');await pg.click('.md [data-close]:has-text("Done")')
    # existing customer autofills address
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0202');await pg.fill('#fName','Ros');await pg.wait_for_timeout(150);await pg.locator('#fDD button').first.dispatch_event('mousedown')
    print('autofill:',await pg.input_value('#fAddr'));await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    # add customer manually without address, then edit to add
    await pg.goto(URL+'#customers');await pg.click('#cAdd');await pg.fill('#cfN','Ben Go');await pg.click('#cf button.pri');await pg.wait_for_timeout(300)
    print('customers',await pg.evaluate("__LT.S.customers.map(c=>[c.name,c.address])"))
    print('orders',await pg.evaluate("__LT.S.recent.map(o=>[o.laundryNumber,o.address])"))
    await pg.goto(URL+'#today');await pg.click('.jo-no:has-text("0200")');await pg.wait_for_selector('#oRc');print('detail has address:', 'Mabini' in await pg.text_content('.md'));await pg.click('#oRc');await pg.wait_for_selector('.rc');print('receipt:',(await pg.text_content('.rc'))[:160])
    print('ERR',errs);await b.close()
asyncio.run(main())
