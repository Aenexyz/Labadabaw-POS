"""Gas tanks on the owner dashboard: up to 2 tanks of 220 loads/dryer runs, used in order. Edit lives in Settings."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
LEVELS="[...document.querySelectorAll('#gasC figure[data-left]')].map(f=>+f.dataset.left)"
async def edit_used(pg,n):
  await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#stGasE');await pg.click('#stGasE');await pg.wait_for_selector('#geU');await pg.fill('#geU',str(n));await pg.click('#gef button.go');await pg.wait_for_timeout(300)
  await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC figure');await pg.wait_for_timeout(300)
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    await owner_login(pg);await pg.wait_for_selector('#gasC h2')
    two=await pg.evaluate("(()=>{const d=new Date(Date.now()-2*864e5);const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T08:00'})()")
    await pg.click('#gasNew');await pg.wait_for_selector('#gnD');await pg.fill('#gnD',two);check('no size box (always 220)',await pg.locator('#gnC').count(),0);await pg.fill('#gnU','76');await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    check('tank 1: 144 left',await pg.evaluate(LEVELS),[144])
    avg=await pg.evaluate("[...document.querySelectorAll('#gasC .kv')].find(k=>k.textContent.startsWith('Average use')).querySelector('b').textContent")
    days=await pg.evaluate("(Date.now()-new Date(__LT.S.config.gasTank.startedAt))/864e5")
    check('average includes already used: 76 over days since install',avg,f"{76/days:.1f} loads/dryer runs a day")
    rows=await pg.evaluate("[...document.querySelectorAll('#gasC .kv span:first-child')].map(e=>e.textContent)")
    check('card shows only Installed, Average use, Expected to run out',rows,['Installed','Average use','Expected to run out'])
    check('no Edit button on the dashboard',await pg.locator('#gasCap').count(),0)
    await pg.click('#gasNew');await pg.wait_for_selector('#gnf');await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    check('2 tanks: 144 + 220',await pg.evaluate(LEVELS),[144,220]);check('installed dates for both','Tank 1:' in await pg.text_content('#gasC') and 'Tank 2:' in await pg.text_content('#gasC'),True)
    check('max 2: button off',await pg.is_disabled('#gasNew'),True)
    await edit_used(pg,220);await pg.goto(LOCAL+'#today');await add_order(pg,'0001','Juan',loads=3,dryer=1)
    await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC figure');await pg.wait_for_timeout(300)
    check('tank 1 empty, tank 2 in use with 216',await pg.evaluate(LEVELS),[0,216])
    check('captions: empty / in use',await pg.evaluate("[...document.querySelectorAll('#gasC figcaption span')].map(e=>e.textContent)"),['empty','in use'])
    check('button replaces the empty tank','replaces empty' in await pg.text_content('#gasNew'),True)
    await pg.click('#gasNew');await pg.wait_for_selector('#gnf');await pg.click('#gnf button.go');await pg.wait_for_timeout(400)
    check('after replacing: 216 + 220',await pg.evaluate(LEVELS),[216,220])
    await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#stGas');t=await pg.text_content('#stGas')
    check('settings lists tanks and the earlier tank','Tank 1' in t and 'Tank 2' in t and 'Earlier tank' in t and '220 uses' in t,True)
    # owner moves tank 1's install date in Settings: orders before it stop counting
    await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#stGasE');await pg.click('#stGasE');await pg.wait_for_selector('#geD')
    check('install date field filled in',len(await pg.input_value('#geD')),16)
    later=await pg.evaluate("(()=>{const d=new Date(Date.now()+30e3);const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T'+p(d.getHours())+':'+p(d.getMinutes())})()")
    await pg.fill('#geD',two);await pg.fill('#geU','0');await pg.click('#gef button.go');await pg.wait_for_timeout(300)
    check('settings shows tank 1 install date','Tank 1 installed' in await pg.text_content('#stGas'),True)
    await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC figure');await pg.wait_for_timeout(300)
    check('install date shown on the card',await pg.evaluate("document.querySelector('#gasC .kv b').textContent.startsWith('Tank 1:')"),True)
    check('no page errors',pg.errs,[]);await pg.goto(LOCAL+'#dashboard');await pg.wait_for_selector('#gasC figure');await pg.wait_for_timeout(300);await pg.locator('#gasC').screenshot(path='/tmp/gas3.png');await b.close()
asyncio.run(main())
