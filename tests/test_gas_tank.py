"""Gas tank gauge on the owner dashboard: loads + extra dryer runs since the tank was installed, out of 220."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    await add_order(pg,'0001','Juan',loads=3,dryer=1);await add_order(pg,'0002','Maria',loads=2)
    await owner_login(pg);await pg.wait_for_selector('#gasC h2');check('dashboard shows gas tank set-up',await pg.locator('#gasNew').count(),1)
    two=await pg.evaluate("(()=>{const d=new Date(Date.now()-2*864e5);const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T08:00'})()")
    await pg.click('#gasNew');await pg.wait_for_selector('#gnD');await pg.fill('#gnD',two);check('default tank size 220',await pg.input_value('#gnC'),'220');await pg.click('#gnf button.go');await pg.wait_for_timeout(500)
    t=await pg.text_content('#gasC')
    check('uses = 5 loads + 1 dryer run = 6, 214 left','214 of 220' in t and 'Used since' in t and '6 (5 loads + 1 dryer runs)' in t,True)
    check('percent shown','97%' in t,True)
    check('estimate shown','Expected to run out' in t and 'in about' in t,True)
    await pg.screenshot(path='/tmp/gas.png',clip=await pg.locator('#gasC').bounding_box())
    # removed orders don't count
    await pg.goto(LOCAL+'#today');await pg.click('.jo:has(.jo-no:text-is("0002")) [data-rmo]');await pg.fill('#askIn','test');await pg.click('#askOk');await pg.wait_for_timeout(300)
    await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC .gas-pct');await pg.wait_for_timeout(300);check('removed order not counted','216 of 220' in await pg.text_content('#gasC'),True)
    # new tank resets the count and keeps history
    await pg.click('#gasNew');await pg.wait_for_selector('#gnD');await pg.click('#gnf button.go');await pg.wait_for_timeout(500)
    t=await pg.text_content('#gasC');check('new tank: full again','220 of 220' in t and '100%' in t,True);check('last tank remembered','Last tank: 4 uses' in t,True)
    # low tank colours
    # edit current tank: 76 already used
    await pg.click('#gasCap');await pg.wait_for_selector('#geU');await pg.fill('#geU','76');await pg.click('#gef button.go');await pg.wait_for_timeout(400)
    t=await pg.text_content('#gasC');check('76 already used: 144 of 220 left','144 of 220' in t and '76 already used' in t and '65%' in t,True)
    await pg.goto(LOCAL+'#today');await add_order(pg,'0004','Rosa',loads=2,dryer=1);await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC .gas-pct');await pg.wait_for_timeout(300)
    check('new orders count on top: 141 left','141 of 220' in await pg.text_content('#gasC'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
