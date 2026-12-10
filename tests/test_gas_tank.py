"""Gas tanks on the owner dashboard: up to 2 tanks of 220 loads/dryer runs, used in order."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
def pct_text(t,s): return s in t
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    await owner_login(pg);await pg.wait_for_selector('#gasC h2')
    check('button says Add new gas tank','Add new gas tank' in await pg.text_content('#gasNew'),True)
    two=await pg.evaluate("(()=>{const d=new Date(Date.now()-2*864e5);const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T08:00'})()")
    await pg.click('#gasNew');await pg.wait_for_selector('#gnD');await pg.fill('#gnD',two);check('default 220',await pg.input_value('#gnC'),'220');await pg.fill('#gnU','76');await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    t=await pg.text_content('#gasC');check('1 tank, 76 used: 144 of 220 left','144 of 220' in t and 'Space for a2nd tank' in t,True)
    # second tank
    await pg.click('#gasNew');await pg.wait_for_selector('#gnC');check('second tank: no date or already-used fields',(await pg.locator('#gnD').count(),await pg.locator('#gnU').count()),(0,0));await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    t=await pg.text_content('#gasC');check('2 tanks: 364 of 440 left','364 of 440' in t and '(2 tanks)' in t,True)
    check('tank 1 in use, tank 2 spare','Tank 1144 left · in use' in t and 'Tank 2220 left · spare' in t,True)
    check('max 2: button off',await pg.is_disabled('#gasNew'),True)
    # use up tank 1 (144 more) -> tank 2 in use
    await pg.click('#gasCap');await pg.wait_for_selector('#geU');await pg.fill('#geU','220');await pg.click('#gef button.go');await pg.wait_for_timeout(400)
    await pg.goto(LOCAL+'#today');await add_order(pg,'0001','Juan',loads=3,dryer=1);await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC .gas-pct');await pg.wait_for_timeout(300)
    t=await pg.text_content('#gasC');check('tank 1 empty, tank 2 has 216','Tank 10 left · empty' in t and 'Tank 2216 left · in use' in t,True)
    check('button replaces the empty tank','replaces empty' in await pg.text_content('#gasNew') and not await pg.is_disabled('#gasNew'),True)
    await pg.click('#gasNew');await pg.wait_for_selector('#gnC');check('says it replaces tank 1','replaces it' in await pg.text_content('.md'),True);await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    t=await pg.text_content('#gasC');check('after replacing: 216 + 220 = 436 of 440','436 of 440' in t,True)
    check('old tank in history','Last tank: 220 uses' in t,True)
    check('no page errors',pg.errs,[]);await pg.screenshot(path='/tmp/gas2.png',clip=await pg.locator('#gasC').bounding_box());await b.close()
asyncio.run(main())
