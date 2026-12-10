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
    await pg.fill('#suName','Suds Laundry');await pg.fill('#suStaff','Ana\nBen');await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234');await pg.fill('#suDet','20');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button');await pg.click('#lkGo');await pg.wait_for_selector('.addbig')
    print('landed on',await pg.evaluate('location.hash'))
    for n,name,init in [('0088','Juan Cruz',0),('0089','Maria Santos',650),('0090','Lito',100)]:
      await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum',n);await pg.fill('#fName',name);await pg.fill('#fLoads','3');await pg.check('#fSvc input');await pg.fill('#fInit',str(init));await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("saved")');await pg.click('.md [data-close]:has-text("Done")')
    await pg.wait_for_selector('.jo');print('cards',await pg.locator('.jo').count())
    # mark paid 0088 via GCash
    await pg.click('.jo:has-text("0088") [data-qp]');await pg.click('.paygrid button[data-v=GCash]');await pg.fill('#qpRef','GC123');await pg.click('#qpOk');await pg.wait_for_timeout(500)
    # deliver 0089 (paid) and 0090 (unpaid -> collect then deliver)
    await pg.click('.jo:has-text("0089") [data-dl]');await pg.wait_for_timeout(400)
    await pg.click('.jo:has-text("0090") [data-dl]');await pg.click('#dPay');await pg.click('#qpOk');await pg.wait_for_timeout(700)
    print(await pg.evaluate("__LT.S.recent.map(o=>[o.laundryNumber,o.paymentStatus,o.remainingBalance,o.delivered])"))
    print('pays',await pg.evaluate("__LT.S.payments.map(p=>[p.laundryNumber,p.amount,p.paymentMethod,p.referenceNumber])"))
    print('tiles',await pg.text_content('#tTiles'))
    await pg.screenshot(path='/tmp/jo.png',full_page=True)
    await pg.click('.jo:has-text("0088") [data-qp]') if await pg.locator('.jo:has-text("0088") [data-qp]').count() else None
    await pg.set_viewport_size({'width':390,'height':844});await pg.goto(URL+'#today');await pg.wait_for_timeout(400);await pg.screenshot(path='/tmp/jo_m.png')
    await pg.click('.jo:has-text("0088") [data-dl]');await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/jo_m2.png')
    print('ERR',errs);await b.close()
asyncio.run(main())
