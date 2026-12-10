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
    await pg.fill('#suName','S');await pg.fill('#suStaff','Ana');await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234');await pg.fill('#suDet','20');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button');await pg.click('#lkGo');await pg.click('.addbig');await pg.wait_for_selector('#fNum')
    await pg.fill('#fNum','0100');await pg.fill('#fLoads','2')
    # via header button
    await pg.click('#fNewP');await pg.fill('#npfN','Zonrox');await pg.fill('#npfP','12.50');await pg.click('#npf button.go');await pg.wait_for_timeout(300)
    # via dropdown option
    await pg.click('#fAdd');await pg.locator('#fItems select').last.select_option('__new');await pg.fill('#npfN','Laundry bag');await pg.fill('#npfP','15');await pg.click('#npf button.go');await pg.wait_for_timeout(300)
    await pg.locator('#fItems [data-k=qty]').first.fill('2')
    # duplicate name -> reuses existing
    await pg.click('#fNewP');await pg.fill('#npfN','zonrox');await pg.fill('#npfP','99');await pg.click('#npf button.go');await pg.wait_for_timeout(300)
    print('products',await pg.evaluate("__LT.S.products.map(p=>[p.productName,p.defaultPrice])"))
    print('slip',await pg.text_content('#sBody'))
    await pg.screenshot(path='/tmp/np.png')
    await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("saved")')
    print('order items',await pg.evaluate("__LT.S.recent[0].additionalItems.map(i=>[i.name,i.qty,i.subtotal])"),await pg.evaluate("__LT.S.recent[0].totalAmount"))
    print('ERR',errs);await b.close()
asyncio.run(main())
