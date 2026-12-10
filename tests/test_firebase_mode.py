"""Firebase mode against a stand-in Firebase (tests/fake_firebase) that enforces the same rules as firestore.rules.
Owner email = owner@test.ph / ownerpw (only for first setup). Shop = username Labadabaw / testpin (test-only password).
Owner access is unlocked with the PIN only; until an owner PIN is saved, the shop password works as the PIN."""
import asyncio,os
from playwright.async_api import async_playwright
from helpers import *
async def fake(route):
  await route.fulfill(path=os.path.join(HERE,'fake_firebase',route.request.url.rsplit('/',1)[-1]),content_type='text/javascript')
async def login(pg,user,pw):
  await pg.wait_for_selector('#lg');await pg.fill('#lgE',user);await pg.fill('#lgP',pw);await pg.click('#lg button.go')
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p);await pg.route('https://www.gstatic.com/firebasejs/**',fake);await pg.goto(INDEX)
    await login(pg,'stranger@test.ph','strangerpw');await pg.wait_for_selector('#dnO');check('unknown account blocked',True,True);await pg.click('#dnO')
    await login(pg,'owner@test.ph','nope');await pg.wait_for_timeout(200);check('wrong password message',await pg.text_content('#lgX'),'Wrong username or password.')
    await pg.fill('#lgP','ownerpw');await pg.click('#lg button.go');await pg.wait_for_selector('#su')
    check('setup prefills shop account',await pg.input_value('#suAcc'),'labadabaw@labadabaw-pos.firebaseapp.com')
    await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff','Ana\nBen');await pg.fill('#suDet','20');await pg.click('#su button.big');await pick_staff(pg,'Ana')
    await add_order(pg,'0088','Juan',loads=3)
    await pg.click('#menuBtn');await pg.wait_for_selector('#sfOut',state='visible');await pg.click('#sfOut')
    await pg.wait_for_selector('#lg');check('username prefilled',await pg.input_value('#lgE'),'Labadabaw')
    await pg.fill('#lgP','testpin');await pg.click('#lg button.go');await pick_staff(pg,'Ben')
    await add_order(pg,'0089','Lito',loads=2,dryer=1);await mark_paid(pg,'0089',method='Maya')
    await pg.click('.jo:has(.jo-no:text-is("0089")) [data-dl]');await pg.wait_for_timeout(250)
    o={x['no']:x for x in await orders(pg)};check('shop: order, payment, delivery',(o['0089']['total'],o['0089']['status'],o['0089']['delivered']),(450,'Paid',True))
    # same-moment duplicate from another device (not yet seen here)
    await pg.evaluate("""(()=>{const D=window.__fakeD;const k='n_0090';D.orders[k]={orderId:'ord_other',laundryNumber:'0090',numberKey:k,status:'Active',customerNameSnapshot:'Other device',receivedAt:new Date().toISOString(),receivedDate:'x',totalAmount:200,remainingBalance:200,totalPaid:0,paymentStatus:'Unpaid',open:true,delivered:false,loads:1};window.__fakeSave()})()""")
    await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum','0090');await pg.click('#bSave');await pg.wait_for_selector('.md h2:has-text("already used")');check('same-moment duplicate blocked',True,True);await pg.click('.md [data-close]');await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    check('payments still cannot be edited',await pg.evaluate("(async()=>{const p=__LT.S.payments[0];return __LT.S.store.update('payments/'+p._id,{amount:1}).then(()=>'allowed',e=>e.code)})()"),'permission-denied')
    # owner unlock on the shop device
    # owner access from the "Who's working?" screen: PIN only, no email
    await switch_user(pg);await pg.click('.owner-btn');await pg.click('#lkGo');await pg.wait_for_selector('#opin')
    check('owner unlock asks only for a PIN',(await pg.locator('#obE').count(),await pg.locator('#obSw').count()),(0,0))
    await pg.fill('#opin','0000');await pg.click('#opf button.pri');await pg.wait_for_timeout(300);check('wrong PIN',await pg.text_content('#operr'),'Wrong PIN.')
    await pg.fill('#opin','testpin');await pg.click('#opf button.pri');await pg.wait_for_selector('#kDay')
    check('owner menu groups',await pg.evaluate("[...document.querySelectorAll('.nav a')].map(a=>a.dataset.h)"),['dashboard','reports','today','receivables','payments','records','products','customers','owner','audit'])
    await pg.wait_for_timeout(300);check('owner PIN saved (hashed) for next time',await pg.evaluate("!!window.__fakeD.config.main.ownerPinHash"),True)
    await pg.goto(INDEX+'#products');await pg.wait_for_selector('#sList [data-el]');await pg.click('#sList [data-el]');await pg.wait_for_selector('#spP');await pg.fill('#spP','220');await pg.click('#spf button.go');await pg.wait_for_timeout(300)
    check('owner price change; old order keeps 200',(await pg.evaluate("__LT.S.config.pricePerLoad"),await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0088').pricePerLoad")),(220,200))
    # change the owner PIN in Settings
    await pg.goto(INDEX+'#owner');await pg.wait_for_selector('#ssO');await pg.fill('#ssO','testpin');await pg.fill('#ssN','4321');await pg.click('#ssS');await pg.wait_for_timeout(300)
    await staff_login(pg,'Ben')
    # staff edits an order: PIN box, works offline now that the PIN is saved
    await pg.context.set_offline(True);await pg.evaluate("window.__offline=true")
    await pg.click('.jo [data-ed]');await pg.wait_for_selector('#opin');await pg.fill('#opin','testpin');await pg.click('#opf button.pri');await pg.wait_for_timeout(200)
    check('old PIN no longer works',await pg.text_content('#operr'),'Wrong PIN.')
    await pg.fill('#opin','4321');await pg.click('#opf button.pri');await pg.wait_for_selector('#eSave');check('new PIN unlocks, even offline',True,True);await pg.keyboard.press('Escape')
    await pg.context.set_offline(False);await pg.evaluate("window.__offline=false");await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('#ownLock')?.click()")
    # OFFLINE: keep working, then upload
    await pg.goto(INDEX+'#today');await pg.wait_for_selector('.jo')
    await pg.context.set_offline(True);await pg.evaluate("window.__offline=true");await pg.wait_for_timeout(200)
    check('offline banner shown','Offline' in await pg.text_content('#banner'),True)
    await add_order(pg,'0095','Rosa',loads=2);await mark_paid(pg,'0095')
    o={x['no']:x for x in await orders(pg)};check('offline: order + payment saved on device',(o['0095']['status'],o['0095']['bal']),('Paid',0))
    check('offline: changes waiting to upload',await pg.evaluate("window.__queued>0"),True)
    check('banner counts waiting changes','waiting' in await pg.text_content('#banner'),True)
    await pg.context.set_offline(False);await pg.evaluate("window.__offline=false");await pg.wait_for_timeout(900)
    check('back online: all uploaded',await pg.evaluate("window.__queued"),0)
    check('uploaded order + payment on server',await pg.evaluate("(()=>{const D=window.__fakeD;return [!!D.orders.n_0095,Object.values(D.payments).some(p=>p.laundryNumber==='0095')]})()"),[True,True])
    check('offline banner gone','Offline' in (await pg.text_content('#banner') or ''),False)
    check('no rule refusals except the payment-edit test',await pg.evaluate("window.__denials"),['update payments'])
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
