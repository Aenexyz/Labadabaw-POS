"""Firebase mode: hidden summary/main for Siri, kept current by the app, not shown in the UI."""
import asyncio,os,json,datetime as dt
from playwright.async_api import async_playwright
from helpers import *
async def fake(route):
  await route.fulfill(path=os.path.join(HERE,'fake_firebase',route.request.url.rsplit('/',1)[-1]),content_type='text/javascript')
SUMJ="window.__fakeD.summary&&window.__fakeD.summary.main"
async def wait_sum(pg,cond,timeout=80000):
  await pg.wait_for_function(f"(()=>{{const s={SUMJ};return !!s&&({cond})}})()",timeout=timeout)
  return await pg.evaluate(SUMJ)
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await pg.route('https://www.gstatic.com/firebasejs/**',fake);await pg.goto(INDEX)
    await pg.wait_for_selector('#lg');await pg.fill('#lgE','owner@test.ph');await pg.fill('#lgP','ownerpw');await pg.click('#lg button.go');await pg.wait_for_selector('#su')
    await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff','Ana\nBen');await pg.click('#su button.big');await pick_staff(pg,'Ana')
    await add_order(pg,'0100','Juan',loads=3,dryer=1);await mark_paid(pg,'0100')          # 600+50 cash, Ana
    await add_order(pg,'0101','Maria',loads=1);await mark_paid(pg,'0101',method='MariBank') # 200 MariBank
    await add_order(pg,'0102','',loads=2)                                                   # 400 unpaid
    await pg.click('[data-int="Villa"]');await pg.wait_for_selector('#inQ');await pg.fill('#inQ','2');await pg.click('#inf button.go');await pg.wait_for_timeout(300);await pg.keyboard.press('Escape')
    s=await wait_sum(pg,"s.today.loads===6&&s.today.villaLoads===2")
    t=s['today']
    check('today figures',(t['jobOrders'],t['loads'],t['sales'],t['received'],t['cash'],t['maribank'],t['bpi'],t['unpaid'],t['dryerRuns']),(3,6,1250,850,650,200,0,400,1))
    check('cash by staff',t['cashByStaff'],{'Ana':650})
    check('detergent used today (8 loads / 34)',t['detergentGallons'],0.2)
    check('week and month include today',(s['week']['sales'],s['month']['sales'],s['month']['from'][-2:]),(1250,1250,'01'))
    check('outstanding (all unpaid now)',(s['outstandingAll'],s['unpaidJobOrdersAll']),(400,1))
    sp=s['speech']['today'];print('   speech:',sp)
    check('speech: today sentence','6 loads from 3 job orders' in sp and 'Sales 1,250 pesos' in sp and 'Received 850 pesos: cash 650 pesos, MariBank 200 pesos' in sp and 'Unpaid 400 pesos' in sp and 'Also 2 villa loads, no charge.' in sp,True)
    check('speech: cash by staff',s['speech']['cash'],'Cash received today: 650 pesos. By Ana 650 pesos.')
    check('speech: unpaid',s['speech']['unpaid'],'1 job order is unpaid, 400 pesos in total.')
    check('stamped with date and time',(s['date']==dt.date.today().isoformat(),bool(s.get('updatedAt')),s['updatedBy']),(True,True,'Ana'))
    # not shown anywhere in the app
    shown=await pg.evaluate("document.body.innerText")
    check('hidden from the UI','summary' not in shown.lower() and 'siri' not in shown.lower(),True)
    # later change updates it (within about a minute)
    await mark_paid(pg,'0102',method='BPI')
    s=await wait_sum(pg,"s.today.bpi===400",timeout=90000)
    check('updates after a change',(s['today']['received'],s['today']['unpaid'],s['outstandingAll']),(1250,0,0))
    # CLOSE SHOP writes right away
    n0=await pg.evaluate(f"{SUMJ}.updatedAt")
    await pg.click('#whoBtn');await pg.wait_for_selector('#csGo');await pg.click('#csGo');await pg.wait_for_timeout(2500)
    check('close shop refreshes the summary',await pg.evaluate(f"{SUMJ}.updatedAt")!=n0,True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
