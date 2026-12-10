"""Owner adds and edits previous job orders one day at a time (Settings); Laundry records are grouped by day."""
import asyncio,datetime as dt
from playwright.async_api import async_playwright
from helpers import *
async def row(pg,i,n,c,l,p):
  r=pg.locator('#pdB tr[data-new]').nth(i)
  for cls,v in (('.pN',n),('.pC',c),('.pL',l),('.pP',p)): await r.locator(cls).fill(str(v))
async def setday(pg,d):
  await pg.fill('#pdD',d);await pg.dispatch_event('#pdD','change');await pg.wait_for_timeout(300)
async def save(pg):
  await pg.click('#pdSave');await pg.wait_for_timeout(700)
async def main():
  d1=(dt.date.today()-dt.timedelta(days=3)).isoformat();d2=(dt.date.today()-dt.timedelta(days=2)).isoformat()
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg,products=())
    await add_order(pg,'500','Today walk-in',loads=1)
    await owner_login(pg);await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#pdD')
    check('no import from Excel any more',await pg.locator('#imF').count(),0)
    ph=await pg.evaluate("[...document.querySelectorAll('#pdB tr[data-new]:first-child input')].map(i=>i.placeholder)")
    check('placeholders',ph,['Laundry number','Customer name','Loads','Amount paid'])
    check('defaults to yesterday',await pg.input_value('#pdD'),(dt.date.today()-dt.timedelta(days=1)).isoformat())
    await setday(pg,d1)
    await row(pg,0,'0100','Ana Cruz',1,200);await row(pg,1,'101','Ben Uy',2,150);await row(pg,2,'102','',1,'')
    check('total updates as you type',await pg.locator('#pdB tr[data-new]').nth(1).locator('.pT').text_content(),'₱400.00')
    await save(pg)
    o={x['no']:x for x in await orders(pg)}
    check('0100 paid, leading zero kept',(o['0100']['status'],o['0100']['total'],o['0100']['delivered']),('Paid',200,True))
    check('101 partly paid, 250 unpaid',(o['101']['status'],o['101']['bal']),('Partially Paid',250))
    check('102 walk-in unpaid',(o['102']['status'],o['102']['cust']),('Unpaid','Walk-in customer'))
    check('received on that day',await pg.evaluate(f"__LT.S.recent.filter(o=>['0100','101','102'].includes(o.laundryNumber)).every(o=>o.receivedDate==='{d1}')"),True)
    check('payments dated that day',await pg.evaluate("__LT.S.payments.filter(p=>!p.voided).map(p=>[p.laundryNumber,p.paidDate,p.amount]).sort()"),[['0100',d1,200],['101',d1,150]])
    check('day summary','3 job orders' in await pg.text_content('#pdSum') and '₱800.00' in await pg.text_content('#pdSum'),True)
    check('saved rows reload as editable rows',await pg.locator('#pdB tr[data-oid]').count(),3)
    # validation
    await row(pg,0,'500','Dup',1,0);await save(pg)
    check('number used on another day is refused','already used' in await pg.text_content('#pdE'),True)
    await row(pg,0,'103','Too much',1,300);await save(pg)
    check('paid more than total refused','more than the total' in await pg.text_content('#pdE'),True)
    await row(pg,0,'','','','')
    # edit existing: 101 -> 3 loads, paid in full, renamed number 101A; 0100 paid lowered to 100
    r=pg.locator('#pdB tr[data-oid]:has(.pN[value="101"])')
    await r.locator('.pL').fill('3');await r.locator('.pP').fill('600');await r.locator('.pN').fill('101A')
    r0=pg.locator('#pdB tr[data-oid]:has(.pN[value="0100"])');await r0.locator('.pP').fill('100')
    await save(pg);await pg.wait_for_timeout(300)
    o={x['no']:x for x in await orders(pg)}
    check('101 renamed to 101A, 3 loads, paid',('101' in o,o['101A']['total'],o['101A']['status']),(False,600,'Paid'))
    check('0100 now partly paid 100',(o['0100']['status'],o['0100']['bal']),('Partially Paid',100))
    check('lowering paid voids old payment and records the new amount',await pg.evaluate("__LT.S.payments.filter(p=>p.laundryNumber==='0100').map(p=>[p.amount,!!p.voided]).sort()"),[[100,False],[200,True]])
    check('101A payments add up to 600',await pg.evaluate("__LT.S.payments.filter(p=>!p.voided&&p.orderId===__LT.S.recent.find(o=>o.laundryNumber==='101A').orderId).reduce((s,p)=>s+p.amount,0)"),600)
    # another day
    await setday(pg,d2);check('other day empty, 5 blank rows',(await pg.locator('#pdB tr[data-oid]').count(),await pg.locator('#pdB tr[data-new]').count()),(0,5))
    await pg.click('#pdAdd');check('add row',await pg.locator('#pdB tr[data-new]').count(),6)
    await row(pg,0,'200','Ana Cruz',2,400);await save(pg)
    check('existing customer reused',await pg.evaluate("__LT.S.customers.filter(c=>c.name==='Ana Cruz').length"),1)
    # remove
    await setday(pg,d1);pg.once('dialog',lambda d:d.accept())
    await pg.click('#pdB tr:has(.pN[value="102"]) [data-prm]');await pg.wait_for_selector('#askIn');await pg.fill('#askIn','mistake');await pg.click('#askOk');await pg.wait_for_timeout(700)
    check('removed order shows as Removed',await pg.locator('#pdB tr.void:has-text("102")').count(),1)
    # records grouped by day
    await pg.goto(LOCAL+'#records');await pg.wait_for_selector('#rB tr');await pg.wait_for_timeout(300)
    hdr=await pg.locator('#rB tr.dayrow').all_text_contents()
    check('records grouped: 3 day headers',len(hdr),3)
    check('newest day first',dt.date.today().strftime('%-d') in hdr[0] and '1 job order' in hdr[0],True)
    check('day header totals',any('2 job orders' in h and '4 loads' in h and 'sales ₱800.00' in h and 'paid ₱700.00' in h for h in hdr),True)
    seq=await pg.evaluate("[...document.querySelectorAll('#rB tr')].map(t=>t.classList.contains('dayrow')?'D':'o').join('')")
    check('each day header is followed by its orders',seq,'DoDoDooo')
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
