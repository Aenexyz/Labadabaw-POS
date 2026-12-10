"""Firebase mode, against a stand-in Firebase that enforces the same rules as firestore.rules.
Owner = owner@test.ph / ownerpw, shop = username Labadabaw / testpin (test-only password)."""
import asyncio,os
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
INDEX='file://'+os.path.abspath(os.path.join(HERE,'..','index.html'))
CHROME=os.environ.get('CHROME') or None
async def fake(route):
  name=route.request.url.rsplit('/',1)[-1]
  await route.fulfill(path=os.path.join(HERE,'fake_firebase',name),content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'})
async def login(pg,email,pw):
  await pg.wait_for_selector('#lg');await pg.fill('#lgE',email);await pg.fill('#lgP',pw);await pg.click('#lg button.go')
async def order(pg,num,loads,init):
  await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum',num);await pg.fill('#fLoads',str(loads));await pg.fill('#fInit',str(init));await pg.click('#bSave')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/fonts.*/**',lambda r:r.abort());await pg.route('https://www.gstatic.com/firebasejs/**',fake)
    await pg.goto(INDEX)
    # 1. stranger account: blocked
    await login(pg,'stranger@test.ph','strangerpw');await pg.wait_for_selector('#dnO');print('1 stranger blocked: OK')
    await pg.click('#dnO');await pg.wait_for_selector('#lg')
    # 2. wrong password
    await pg.fill('#lgE','owner@test.ph');await pg.fill('#lgP','nope');await pg.click('#lg button.go');await pg.wait_for_timeout(200);print('2 wrong password msg:',await pg.text_content('#lgX'))
    # 3. owner sets up the shop
    await pg.fill('#lgP','ownerpw');await pg.click('#lg button.go');await pg.wait_for_selector('#su')
    await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff','Ana\nBen');print('  setup prefills shop account:',await pg.input_value('#suAcc'));await pg.fill('#suDet','20');await pg.click('#su button.big')
    await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button:has-text("Ana")');await pg.click('#lkGo');await pg.wait_for_selector('.addbig')
    print('3 owner badge:',await pg.text_content('#ownBadge'))
    await order(pg,'0088',3,500);await pg.wait_for_selector('.md h2:has-text("saved")');await pg.click('.md [data-close]:has-text("Done")')
    # sign out owner
    await pg.click('#sfOut');await pg.wait_for_selector('#lg')
    # 4. shop account
    await pg.wait_for_selector('#lg');print('4 username prefilled:',await pg.input_value('#lgE'));await pg.fill('#lgP','testpin');await pg.click('#lg button.go');await pg.wait_for_selector('.staffgrid button');await pg.click('.staffgrid button:has-text("Ben")');await pg.click('#lkGo');await pg.wait_for_selector('.jo')
    print('  shop sees order:',await pg.locator('.jo').count(),'card(s)')
    await order(pg,'0089',2,0);await pg.wait_for_selector('.md h2:has-text("saved")');await pg.click('.md [data-close]:has-text("Done")')
    await pg.click('.jo:has-text("0089") [data-qp]');await pg.click('.paygrid button[data-v=Maya]');await pg.click('#qpOk');await pg.wait_for_timeout(300)
    await pg.click('.jo:has-text("0089") [data-dl]');await pg.wait_for_timeout(300)
    await pg.click('.jo:has-text("0088") [data-dl]');await pg.click('#dNo');await pg.wait_for_timeout(300)
    print('  orders:',await pg.evaluate("__LT.S.recent.map(o=>[o.laundryNumber,o.paymentStatus,o.remainingBalance,o.delivered])"))
    # 5. duplicate number saved from another device at the same moment (not yet seen here) -> transaction blocks it
    await pg.evaluate("""(()=>{const D=window.__fakeD;const k='n_0090';D.orders[k]={orderId:'ord_other',laundryNumber:'0090',numberKey:k,status:'Active',customerNameSnapshot:'Other device',receivedAt:new Date().toISOString(),receivedDate:'x',totalAmount:200,remainingBalance:200,totalPaid:0,paymentStatus:'Unpaid',open:true,delivered:false,loads:1};window.__fakeSave()})()""")
    await order(pg,'0090',1,0);await pg.wait_for_selector('.md h2:has-text("already used")');print('5 same-moment duplicate blocked: OK');await pg.click('.md [data-close]')
    await pg.click('#bCancel')
    if await pg.locator('#askOk').count(): await pg.click('#askOk')
    # 6. shop cannot change prices directly
    r=await pg.evaluate("__LT.S.store.set('config/main',{...__LT.S.config,pricePerLoad:1}).then(()=>'WRITE ALLOWED (bad)',e=>e.code)");print('6 shop writes price directly:',r)
    r=await pg.evaluate("__LT.S.store.update('orders/n_0089',{totalAmount:1}).then(()=>'WRITE ALLOWED (bad)',e=>e.code)");print('  shop edits order total directly:',r)
    r=await pg.evaluate("(async()=>{const p=__LT.S.payments[0];return __LT.S.store.update('payments/'+p._id,{amount:1}).then(()=>'WRITE ALLOWED (bad)',e=>e.code)})()");print('  shop edits a payment directly:',r)
    # 7. owner unlock on the shop device -> price change goes through owner session
    await pg.goto(INDEX+'#owner');await pg.wait_for_selector('#unl');await pg.click('#unl');await pg.wait_for_selector('#obP')
    await pg.fill('#obP','wrong');await pg.click('#obf button.pri');await pg.wait_for_timeout(200);print('7 wrong owner pw:',await pg.text_content('#obX'))
    await pg.fill('#obP','ownerpw');await pg.click('#obf button.pri');await pg.wait_for_selector('#spL')
    await pg.fill('#spL','220');await pg.click('#spS');await pg.wait_for_timeout(300)
    print('  price now',await pg.evaluate("__LT.S.config.pricePerLoad"),'| old order still',await pg.evaluate("__LT.S.recent.find(o=>o.laundryNumber==='0088').pricePerLoad"))
    # owner voids a payment and adds a shop account
    await pg.fill('#acN','helper@test.ph');await pg.click('#acA');await pg.wait_for_timeout(300);print('  allowed accounts:',await pg.evaluate("__LT.S.access.staffEmails"))
    await pg.goto(INDEX+'#audit');await pg.wait_for_timeout(500);print('  audit entries:',await pg.locator('#auB tr').count())
    print('denials seen (expected only the 3 direct writes in step 6 + stranger reads):',await pg.evaluate("window.__denials"))
    print('ERRORS',errs);await b.close()
asyncio.run(main())
