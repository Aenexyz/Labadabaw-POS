"""Removing a job order frees its laundry number for reuse; the removed record stays in records as Removed."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def remove(pg,num):
  await pg.click(f'.jo:has(.jo-no:text-is("{num}")) [data-rmo]');await pg.wait_for_selector('#askIn');await pg.fill('#askIn','mistake');await pg.click('#askOk');await pg.wait_for_timeout(600)
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await setup_local(pg)
    await add_order(pg,'0105','Ana',loads=1);await add_order(pg,'0106','Ben',loads=2);await mark_paid(pg,'0105')
    await owner_login(pg);await pg.goto(LOCAL+'#today');await pg.wait_for_selector('.jo')
    await remove(pg,'0105')
    check('removed order kept as Removed under a new key',await pg.evaluate("__LT.S.recent.filter(o=>o.laundryNumber==='0105').map(o=>[o.status,o.numberKey.startsWith('void_')])"),[['Void',True]])
    check('next order keeps its number',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0106').numberKey"),'n_0106')
    check('its payment is cancelled',await pg.evaluate("__LT.S.payments.filter(p=>p.laundryNumber==='0105').every(p=>p.voided)"),True)
    await add_order(pg,'0105','Carla',loads=3)
    act=await pg.evaluate("__LT.S.recent.filter(o=>o.laundryNumber==='0105').map(o=>[o.status,o.customerNameSnapshot,o.numberKey]).sort()")
    check('number 0105 used again by a new order',act,[['Active','Carla','n_0105'],['Void','Ana',act[1][2]]])
    check('duplicate still refused for active numbers',await pg.evaluate("__LT.S.store.createUnique('orders/n_0106',{numberKey:'n_0106'})"),'dup')
    # an order removed before this change still holds its key: creating that number moves it out of the way
    await pg.evaluate("""(async()=>{await __LT.S.store.set('orders/n_0200',{orderId:'ord_old',laundryNumber:'0200',numberKey:'n_0200',status:'Void',loads:1,totalAmount:200,totalPaid:0,remainingBalance:200,receivedDate:'2026-12-01',receivedAt:'2026-12-01T04:00:00.000Z',customerNameSnapshot:'Old',open:false,delivered:true})})()""")
    await pg.wait_for_timeout(300);await add_order(pg,'0200','Dan',loads=1)
    check('old removed order moved aside, new 0200 saved',await pg.evaluate("[__LT.S.recent.find(o=>o.numberKey==='n_0200')?.customerNameSnapshot,!!__LT.S.recent.find(o=>o.numberKey==='void_ord_old')]"),['Dan',True])
    await pg.goto(LOCAL+'#records');await pg.wait_for_selector('#rB tr');await pg.wait_for_timeout(300)
    check('records still show the removed one','Removed' in await pg.text_content('#rB'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
