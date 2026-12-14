"""Owner Reports: Daily / Weekly / Monthly, total sales first, itemized sales grouped per day."""
import asyncio,datetime as dt
from playwright.async_api import async_playwright
from helpers import *
async def setday(pg,d):
  await pg.fill('#pdD',d);await pg.dispatch_event('#pdD','change');await pg.wait_for_timeout(300)
async def row(pg,i,n,c,l,p):
  r=pg.locator('#pdB tr[data-new]').nth(i)
  for cls,v in (('.pN',n),('.pC',c),('.pL',l),('.pP',p)): await r.locator(cls).fill(str(v))
async def main():
  td=dt.date.today();mon=td-dt.timedelta(days=td.weekday())
  # two earlier days in the same week when possible, otherwise in the previous week
  days=[d for d in (td-dt.timedelta(days=1),td-dt.timedelta(days=2)) if d>=mon]
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    await add_order(pg,'700','Ana Cruz',loads=2,dryer=1,products=(('Laundry Detergent',2),))   # 400+50+40=490
    await add_order(pg,'701','',loads=1)                                                         # 200 unpaid
    await mark_paid(pg,'700');await owner_login(pg)
    await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#pdD')
    for i,d in enumerate(days):
      await setday(pg,d.isoformat());await row(pg,0,f'6{i}0','Ben Uy',3,600);await row(pg,1,f'6{i}1','Carla',1,50);await pg.click('#pdSave');await pg.wait_for_timeout(700)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#rpTot .rp-big');await pg.wait_for_timeout(400)
    check('daily: total sales shown first',await pg.text_content('#rpTot .rp-big'),'Total sales₱690.00')
    t=await pg.text_content('#rpTot');check('daily tiles: paid 490, unpaid 200, loads 3, 2 orders','Paid₱490.00' in t and 'Unpaid₱200.00' in t and 'Loads3' in t and 'Job orders2' in t,True)
    L=await pg.text_content('#rpList')
    check('daily list itemizes customer, loads, products, paid/unpaid','Ana Cruz' in L and '2 loads' in L and 'dryer ×1' in L and 'Laundry Detergent ×2' in L and 'Paid' in L and 'Walk-in customer' in L and 'Unpaid' in L,True)
    check('daily: no day headers',await pg.locator('#rpList .rp-day').count(),0)
    check('daily title says Today',(await pg.text_content('#rpH')).startswith('Today'),True)
    check('next arrow off on today',await pg.is_disabled('#rpNext'),True)
    await pg.click('#rpPrev');await pg.wait_for_timeout(400)
    if days: check('previous day: partly paid shown',('₱50.00 paid' in await pg.text_content('#rpList') and '₱150.00 unpaid' in await pg.text_content('#rpList')),True)
    await pg.click('#rpP button[data-v="week"]');await pg.fill('#rpD',td.isoformat());await pg.dispatch_event('#rpD','change');await pg.wait_for_timeout(500)
    wk=690+800*len(days)
    check('weekly: total sales first',await pg.text_content('#rpTot .rp-big'),f'Total sales₱{wk:,}.00')
    hd=await pg.locator('#rpList .rp-day').all_text_contents()
    check('weekly: grouped per day',len(hd),1+len(days))
    check('weekly: days in order, oldest first',hd[-1].startswith(td.strftime('%A')),True)
    if days: check('weekly day header totals','2 job orders' in hd[0] and '4 loads' in hd[0] and '₱800.00' in hd[0] and '₱150.00 unpaid' in hd[0],True)
    await pg.click('#rpP button[data-v="month"]');await pg.wait_for_timeout(500)
    check('monthly shows month name',td.strftime('%B') in await pg.text_content('#rpH'),True)
    check('monthly also grouped per day',await pg.locator('#rpList .rp-day').count()>=1,True)
    check('closing hidden outside daily',await pg.is_hidden('#rpCloseC'),True)
    check('more details holds products sold','Laundry Detergent' in await pg.text_content('#rpProd'),True)
    await pg.click('#rpP button[data-v="day"]');await pg.fill('#rpD',td.isoformat());await pg.dispatch_event('#rpD','change');await pg.wait_for_timeout(400);await pg.click('#rpList [data-oid]:has-text("700")');await pg.wait_for_selector('#oRc')
    check('tapping a sale opens the order',True,True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
