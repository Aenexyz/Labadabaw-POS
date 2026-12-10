"""Owner imports past job orders from an Excel file (built-in .xlsx reader) and from CSV."""
import asyncio,os,datetime as dt,tempfile
from playwright.async_api import async_playwright
from helpers import *
def make_xlsx(path):
  import openpyxl
  wb=openpyxl.Workbook();ws=wb.active;ws.append(['number','customer name','Loads','amount paid','Date'])
  d=dt.datetime.now()-dt.timedelta(days=5)
  rows=[(100,'Ana Cruz',1,200,d),(101,'Ben Uy',2,400,d),(102,'ana cruz',3,600,d+dt.timedelta(days=1)),(103,'Carlo',1,100,d+dt.timedelta(days=1)),(104,'Dina',2,400,d+dt.timedelta(days=2)),(None,'No number',1,200,d),(105,'Future',1,200,dt.datetime.now()+dt.timedelta(days=3)),(101,'Repeat',1,200,d)]
  for r in rows: ws.append(list(r))
  for c in ws['E'][1:]: c.number_format='mm-dd-yy'
  wb.save(path);return d.strftime('%Y-%m-%d')
async def main():
  tmp=tempfile.mkdtemp();x=os.path.join(tmp,'old_orders.xlsx');day0=make_xlsx(x)
  csv=os.path.join(tmp,'more.csv');open(csv,'w').write('Laundry No.,Customer,Loads,Dryer,Amount paid,Payment method,Date\n="0200",Ella,1,1,250,GCash,'+day0+'\n0201,Fred,2,,0,,'+day0+'\n')
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg,products=())
    await add_order(pg,'104','Today walk-in',loads=1)   # 104 already used -> skipped
    await owner_login(pg);await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#imF',state='attached')
    await pg.set_input_files('#imF',x);await pg.wait_for_selector('#imGo')
    k=await pg.text_content('#imP');check('preview: 4 ready, 1 already in app, 3 need fixing','Ready to import4' in k and 'Already in the app1' in k and 'Need fixing3' in k,True)
    check('flags bad rows','no laundry number' in k and 'date is in the future' in k and 'repeated in this file' in k,True)
    check('warns when paid is less: Carlo shows paid 100',('₱100.00' in k),True)
    await pg.select_option('#imM','Maya');await pg.click('#imGo');await pg.wait_for_selector('#imP .hint.ok');check('import done','Imported 4 job orders and 3 new customers' in await pg.text_content('#imP'),True)
    await pg.wait_for_timeout(300)
    o={x['no']:x for x in await orders(pg)}
    check('100 Ana Cruz paid & picked up',(o['100']['status'],o['100']['delivered'],o['100']['total']),('Paid',True,200))
    check('103 Carlo partly paid 100 of 200',(o['103']['status'],o['103']['bal']),('Partially Paid',100))
    check('same customer for Ana Cruz / ana cruz',await pg.evaluate("__LT.S.customers.filter(c=>c.name.toLowerCase()==='ana cruz').length"),1)
    check('payments use chosen method Maya on the row date',await pg.evaluate(f"__LT.S.payments.filter(p=>p.laundryNumber==='101').map(p=>[p.paymentMethod,p.paidDate])"),[['Maya',day0]])
    check('104 skipped (already used)',o['104']['cust'],'Today walk-in')
    # CSV with dryer, method, zero paid, leading zero kept
    await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#imF',state='attached');await pg.set_input_files('#imF',csv);await pg.wait_for_selector('#imGo');await pg.click('#imGo');await pg.wait_for_selector('#imP .hint.ok');await pg.wait_for_timeout(300)
    o={x['no']:x for x in await orders(pg)}
    check('CSV: 0200 keeps leading zero, 1 load + 1 dryer = 250, paid GCash',(o['0200']['total'],o['0200']['status'],o['0200']['dryer'],await pg.evaluate("__LT.S.payments.find(p=>p.laundryNumber==='0200').paymentMethod")),(250,'Paid',1,'GCash'))
    check('CSV: 0201 unpaid (0 paid)',o['0201']['status'],'Unpaid')
    # reimport same file -> everything already in the app
    await pg.goto(LOCAL+'#owner');await pg.wait_for_selector('#imF',state='attached');await pg.set_input_files('#imF',x);await pg.wait_for_selector('#imGo')
    check('re-import: nothing new',await pg.is_disabled('#imGo'),True)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_selector('#rpD');await pg.fill('#rpD',day0);await pg.dispatch_event('#rpD','change');await pg.wait_for_timeout(500)
    check("report for that day: 200+400 + 250+400 = 1,250 charges",'Total charges₱1,250.00' in await pg.text_content('#rpL'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
