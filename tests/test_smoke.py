import asyncio,sys
from playwright.async_api import async_playwright
import os
INDEX='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
CHROME=os.environ.get('CHROME') or None  # path to Chrome/Chromium; None = Playwright's bundled browser
URL=INDEX+'?mode=local'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    pg=await b.new_page(viewport={'width':1280,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    await pg.route('**/fonts.*/**',lambda r:r.abort())
    await pg.goto(URL);await pg.wait_for_selector('#su',timeout=8000)
    await pg.fill('#suName','Suds Laundry');await pg.fill('#suStaff','Owner\nAna');await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234')
    await pg.fill('#suDet','20');await pg.fill('#suFab','15');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button:has-text("Ana")');await pg.click('#lkGo')
    await pg.wait_for_selector('.addbig');print('job orders home ok')
    print('checks',await pg.evaluate("window.__LT.runChecks().filter(x=>!x[1]).map(x=>x[0])"))
    # order 1
    await pg.goto(URL+'#new');await pg.wait_for_selector('#fNum')
    await pg.fill('#fNum','0088');await pg.fill('#fName','Juan Cruz');await pg.fill('#fLoads','3')
    await pg.check('#fSvc input[data-s=dryer]')
    for name,q in [('Laundry Detergent',2),('Fabric Conditioner',1)]:
      await pg.click('#fAdd');sel=pg.locator('#fItems select').last
      val=await sel.evaluate("(s,n)=>[...s.options].find(o=>o.text.startsWith(n)).value",name);await sel.select_option(val)
      if q>1: await pg.locator('#fItems [data-k=qty]').last.fill(str(q))
    await pg.fill('#fInit','500')
    print('slip due',await pg.text_content('.slip .due'))
    await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("Job order saved")');print('saved:',await pg.text_content('.md .no'))
    await pg.click('.md [data-close]:has-text("Done")')
    o=await pg.evaluate("(()=>{const o=[...window.__LT.S.recent][0];return [o.laundryNumber,o.totalAmount,o.totalPaid,o.remainingBalance,o.paymentStatus]})()");print('order',o)
    # duplicate
    await pg.goto(URL+'#new');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0088');await pg.fill('#fLoads','1')
    print('dup msg:',await pg.text_content('#numMsg'))
    await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("already used")');print('dup blocked');await pg.click('.md [data-close]')
    print('suggest:',await pg.text_content('#fSug'))
    await pg.click('#bCancel');
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    # payment
    await pg.goto(URL+'#receivables');await pg.wait_for_selector('#aB [data-p]');await pg.click('#aB [data-p]')
    await pg.wait_for_selector('#qpOk');await pg.click('#qpOk');await pg.wait_for_timeout(600)
    o=await pg.evaluate("(()=>{const o=[...window.__LT.S.recent][0];return [o.totalPaid,o.remainingBalance,o.paymentStatus,window.__LT.S.payments.length]})()");print('after pay',o)
    # reports
    await pg.goto(URL+'#reports');await pg.wait_for_timeout(500);print('report:',(await pg.text_content('#rpPm')))
    # owner settings + price change
    await pg.goto(URL+'#owner');await pg.click('#unl');await pg.fill('#opin','1234');await pg.click('#opf button.pri');await pg.wait_for_selector('#spL')
    await pg.fill('#spL','220');await pg.click('#spS');await pg.wait_for_timeout(400)
    print('after price change, old order std:',await pg.evaluate("window.__LT.S.recent[0].standardSubtotal"),'cfg',await pg.evaluate("window.__LT.S.config.pricePerLoad"))
    # change number
    oid=await pg.evaluate("window.__LT.S.recent[0].orderId")
    await pg.goto(URL+'#records');await pg.wait_for_selector('#rB tr.click');await pg.click('#rB tr.click');await pg.wait_for_selector('#oNum');await pg.click('#oNum')
    await pg.wait_for_selector('#cnN');await pg.fill('#cnN','A-0089');await pg.click('#cnS');await pg.wait_for_timeout(900)
    print('renumbered',await pg.evaluate("window.__LT.S.recent.map(o=>o.laundryNumber)"))
    await pg.keyboard.press('Escape')
    await pg.goto(URL+'#audit');await pg.wait_for_timeout(700);print('audit rows',await pg.locator('#auB tr').count(), (await pg.text_content('#auB'))[:300])
    await pg.goto(URL+'#dashboard');await pg.wait_for_timeout(500);await pg.screenshot(path='/tmp/dash.png',full_page=True)
    await pg.goto(URL+'#new');await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/new.png',full_page=True)
    await pg.set_viewport_size({'width':390,'height':844});await pg.goto(URL+'#records');await pg.wait_for_timeout(400);await pg.screenshot(path='/tmp/mobile.png',full_page=True)
    sw=await pg.evaluate("document.documentElement.scrollWidth");print('mobile scrollWidth',sw)
    print('ERRORS',errs)
    await b.close()
asyncio.run(main())
