"""Firebase mode against a stand-in Firebase (tests/fake_firebase) that enforces the same rules as firestore.rules.
Owner = owner@test.ph / ownerpw. Shop = username Labadabaw / testpin (test-only password)."""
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
    for what,js in [('price',"__LT.S.store.set('config/main',{...__LT.S.config,pricePerLoad:1})"),('order total',"__LT.S.store.update('orders/n_0089',{totalAmount:1})"),('payment',"(async()=>{const p=__LT.S.payments[0];return __LT.S.store.update('payments/'+p._id,{amount:1})})()")]:
      check(f'shop cannot change {what} directly',await pg.evaluate(js+".then(()=>'allowed',e=>e.code)"),'permission-denied')
    # owner unlock on the shop device
    # staff lowers stock (allowed), cannot raise it (refused by rules)
    await pg.evaluate("window.__fakeD.products[Object.keys(window.__fakeD.products)[0]].stock=10;window.__fakeSave()")
    check('rules let staff lower stock',await pg.evaluate("(async()=>{const id=__LT.S.products[0]._id;return __LT.S.store.incr('products/'+id,'stock',-2).then(()=>window.__fakeD.products[id].stock,e=>e.code)})()"),8)
    check('rules stop staff raising stock',await pg.evaluate("(async()=>{const id=__LT.S.products[0]._id;return __LT.S.store.incr('products/'+id,'stock',5).then(()=>'allowed',e=>e.code)})()"),'permission-denied')
    # villa/house loads: staff may add, not delete
    check('rules let staff add villa loads',await pg.evaluate("__LT.S.store.set('internal/int_t1',{entryId:'int_t1',kind:'Villa',loads:2,at:new Date().toISOString(),date:'x',by:'Ben'}).then(()=>'ok',e=>e.code)"),'ok')
    check('rules stop staff deleting them',await pg.evaluate("__LT.S.store.del('internal/int_t1').then(()=>'allowed',e=>e.code)"),'permission-denied')
    # owner access from the "Who's working?" screen (owner password)
    await switch_user(pg);await pg.click('.owner-btn');await pg.click('#lkGo');await pg.wait_for_selector('#obP')
    check('owner unlock asks only for a PIN',(await pg.is_visible('#obE'),await pg.text_content('#obL')),(False,'PIN'))
    await pg.fill('#obP','0000');await pg.click('#obf button.pri');await pg.wait_for_timeout(200);check('wrong PIN',(await pg.text_content('#obX')).startswith('Wrong PIN'),True)
    await pg.fill('#obP','testpin2');await pg.click('#obf button.pri');await pg.wait_for_selector('#kDay')
    check('owner menu groups',await pg.evaluate("[...document.querySelectorAll('.nav a')].map(a=>a.dataset.h)"),['dashboard','reports','today','receivables','payments','records','products','customers','owner','audit'])
    await pg.goto(INDEX+'#products');await pg.wait_for_selector('#sList [data-el]');await pg.click('#sList [data-el]');await pg.wait_for_selector('#spP');await pg.fill('#spP','220');await pg.click('#spf button.go');await pg.wait_for_timeout(300)
    check('owner price change; old order keeps 200',(await pg.evaluate("__LT.S.config.pricePerLoad"),await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0088').pricePerLoad")),(220,200))
    await staff_login(pg,'Ben')
    # fallback: unlock with the real owner email + password
    await pg.click('.jo [data-ed]');await pg.wait_for_selector('#obSw');await pg.click('#obSw');await pg.fill('#obE','owner@test.ph');await pg.fill('#obP','ownerpw');await pg.click('#obf button.pri');await pg.wait_for_selector('#eSave');check('owner email still works as a fallback',True,True);await pg.keyboard.press('Escape')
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
    check('no rule refusals except the direct-write tests',await pg.evaluate("window.__denials"),['update config','update orders','update payments','update products','delete internal'])
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
