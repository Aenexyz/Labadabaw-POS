"""Shared steps for the browser tests (Playwright)."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
INDEX='file://'+os.path.abspath(os.path.join(HERE,'..','index.html'))
LOCAL=INDEX+'?mode=local'
CHROME=os.environ.get('CHROME') or None

async def new_page(p,width=1280,height=900):
  b=await p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
  pg=await b.new_page(viewport={'width':width,'height':height})
  pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
  await pg.route('**/fonts.*/**',lambda r:r.abort())
  return b,pg

async def setup_local(pg,staff='Ana',products=(('#suDet','20'),('#suFab','15'))):
  await pg.goto(LOCAL);await pg.wait_for_selector('#su')
  await pg.fill('#suName','Labadabaw');await pg.fill('#suStaff',staff);await pg.fill('#suPin','1234');await pg.fill('#suPin2','1234')
  for sel,v in products: await pg.fill(sel,v)
  await pg.click('#su button.big');await pick_staff(pg,staff.split('\n')[0])

async def pick_staff(pg,name):
  await pg.wait_for_selector('.staffgrid button');await pg.click(f'.staffgrid button:has-text("{name}")');await pg.click('#lkGo');await pg.wait_for_selector('.addbig')

async def set_step(pg,sel,n):
  await pg.fill(sel+'[data-val]',str(n));await pg.dispatch_event(sel+'[data-val]','input')

async def add_order(pg,num,name='',loads=1,dryer=0,products=(),again=False):
  """products: list of (chip text prefix, qty)."""
  await pg.click('.addbig');await pg.wait_for_selector('#fNum');await pg.fill('#fNum',num)
  if name:
    await pg.fill('#fName',name);await pg.wait_for_timeout(100)
    hit=pg.locator('#fDD button[data-c]',has_text=name)
    if await hit.count(): await hit.first.dispatch_event('mousedown')
    else: await pg.keyboard.press('Escape')
  await set_step(pg,'[data-loads]',loads)
  if dryer: await set_step(pg,'[data-sv="dryer"]',dryer)
  for txt,q in products:
    for _ in range(q): await pg.click(f'#fChips [data-p]:has-text("{txt}")')
  total=await pg.text_content('#sTot')
  await pg.click('#bAgain' if again else '#bSave')
  if not again: await pg.wait_for_function("location.hash==='#today'")
  await pg.wait_for_timeout(150)
  return total

async def mark_paid(pg,num,method='Cash',ref=''):
  await pg.click(f'.jo:has(.jo-no:text-is("{num}")) [data-qp]');await pg.wait_for_selector('#qpOk')
  await pg.click(f'.paygrid button[data-v="{method}"]')
  if ref: await pg.fill('#qpRef',ref)
  await pg.click('#qpOk');await pg.wait_for_timeout(250)

async def pay_part(pg,num,amount,method='Cash'):
  await pg.click(f'.jo:has(.jo-no:text-is("{num}")) [data-qp]');await pg.wait_for_selector('#qpPart');await pg.click('#qpPart')
  await pg.wait_for_selector('#pA');await pg.fill('#pA',str(amount));await pg.click(f'#pM button[data-v="{method}"]');await pg.click('#pS');await pg.wait_for_timeout(250)

def orders(pg):
  return pg.evaluate("__LT.S.recent.map(o=>({no:o.laundryNumber,total:o.totalAmount,paid:o.totalPaid,bal:o.remainingBalance,status:o.paymentStatus,delivered:!!o.delivered,dryer:o.dryerCount||0,state:o.status,cust:o.customerNameSnapshot}))")

def check(label,got,exp):
  ok=got==exp;print(('PASS' if ok else 'FAIL'),label,'' if ok else f'(got {got!r}, expected {exp!r})');return ok

async def switch_user(pg):
  await pg.click('#whoBtn');await pg.click('#askOk');await pg.wait_for_selector('.staffgrid button')

async def owner_login(pg,pin='1234',password=None):
  """Use the Owner button on the "Who's working?" screen (PIN locally, owner password on Firebase)."""
  await switch_user(pg);await pg.click('.owner-btn');await pg.click('#lkGo')
  if password: await pg.wait_for_selector('#obP');await pg.fill('#obP',password);await pg.click('#obf button.pri')
  else: await pg.wait_for_selector('#opin');await pg.fill('#opin',pin);await pg.click('#opf button.pri')
  await pg.wait_for_selector('#kDay')

async def staff_login(pg,name):
  await switch_user(pg);await pick_staff(pg,name)
