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
    s=await wait_sum(pg,"s.loads===6&&s.cashOnHand===650")
    check('only the six figures (plus date, sentence, time)',sorted(s.keys()),sorted(['date','loads','totalSales','cashOnHand','totalUnpaid','detergentGallonsLeft','gasTankPercentLeft','speech','updatedAt','yesterday']))
    check('figures',(s['loads'],s['totalSales'],s['cashOnHand'],s['totalUnpaid'],s['detergentGallonsLeft'],s['gasTankPercentLeft']),(6,1250,650,400,None,None))
    print('   speech:',s['speech'])
    check('sentence','6 loads today. Total sales 1,250 pesos. Cash on hand 650 pesos. Total unpaid 400 pesos.' in s['speech'],True)
    check('date is today',s['date'],dt.date.today().isoformat())
    check('yesterday: empty so far',(s['yesterday']['date'],s['yesterday']['loads'],s['yesterday']['totalSales']),((dt.date.today()-dt.timedelta(days=1)).isoformat(),0,0))
    # start gas and detergent tracking (owner): 1 gas tank (220) and 2 gallons (68)
    await switch_user(pg);await pg.click('.owner-btn');await pg.click('#lkGo');await pg.wait_for_selector('#opin');await pg.fill('#opin','testpin');await pg.click('#opf button.pri');await pg.wait_for_selector('#kDay');await pg.goto(INDEX+'#dashboard');await pg.wait_for_selector('#gasNew');await pg.click('#gasNew');await pg.wait_for_selector('.md form');await pg.click('.md form button.go');await pg.wait_for_timeout(500)
    await pg.wait_for_selector('#detD #detNew');await pg.click('#detD #detNew');await pg.wait_for_selector('#dnf');await pg.click('[data-dq][data-step="1"]');await pg.click('#dnf button.go');await pg.wait_for_timeout(500)
    await pg.goto(INDEX+'#owner');await pg.wait_for_selector('#pdD');r=pg.locator('#pdB tr[data-new]').nth(0)
    for cls,v in (('.pN','0090'),('.pC','Lito'),('.pL','3'),('.pP','250')): await r.locator(cls).fill(v)
    await pg.click('#pdSave');await pg.wait_for_timeout(800)
    await pg.goto(INDEX+'#today');await pg.wait_for_selector('.addbig');await add_order(pg,'0103','Ana',loads=11)
    s=await wait_sum(pg,"s.gasTankPercentLeft!=null&&s.detergentGallonsLeft!=null&&s.loads===17&&s.yesterday.loads===3",timeout=90000)
    check('gas % left: 220-11 uses -> 95%',s['gasTankPercentLeft'],95)
    check('detergent gallons left: 68-11 loads -> 1.7',s['detergentGallonsLeft'],1.7)
    y=s['yesterday'];print('   yesterday:',y['speech'])
    check('yesterday figures',(y['loads'],y['totalSales'],y['cashOnHand'],y['unpaid']),(3,600,250,350))
    check('yesterday sentence',y['speech'].endswith('3 loads. Total sales 600 pesos. Cash on hand 250 pesos. Still unpaid from yesterday 350 pesos.'),True)
    check('sentence has supplies','Detergent: 1.7 gallons left. Gas tank: 95 percent left.' in s['speech'],True)
    # not shown anywhere in the app
    shown=await pg.evaluate("document.body.innerText")
    check('hidden from the UI','summary' not in shown.lower() and 'siri' not in shown.lower(),True)
    # later change updates it (within about a minute)
    await mark_paid(pg,'0102',method='BPI')
    s=await wait_sum(pg,"s.totalUnpaid===2550",timeout=90000)
    check('updates after a change (unpaid paid by BPI: cash unchanged)',(s["totalUnpaid"],s["cashOnHand"]),(2550,650))
    # CLOSE SHOP writes right away
    n0=await pg.evaluate(f"{SUMJ}.updatedAt")
    await pg.click('#whoBtn');await pg.wait_for_selector('#csGo');await pg.click('#csGo');await pg.wait_for_timeout(2500)
    check('close shop refreshes the summary',await pg.evaluate(f"{SUMJ}.updatedAt")!=n0,True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
