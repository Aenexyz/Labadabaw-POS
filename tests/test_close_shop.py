"""CLOSE SHOP: the person button opens a big CLOSE SHOP button that saves the day's snapshot, then goes to Who's working."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p,390,844);await setup_local(pg,staff='Ionne\nMaricel')
    await add_order(pg,'0088','Juan',loads=3,dryer=1);await add_order(pg,'0089','Maria',loads=2);await mark_paid(pg,'0089')
    await pg.click('#whoBtn');await pg.wait_for_selector('#csGo');check('big CLOSE SHOP button',await pg.text_content('#csGo'),'CLOSE SHOP')
    await pg.screenshot(path='/tmp/close.png')
    await pg.click('#csGo');await pg.wait_for_selector('.staffgrid button');check('goes to Who\'s working',True,True)
    c=await pg.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('laundry-tracker-local-v1')).closings;const k=Object.keys(d)[0];return d[k]})()")
    check('snapshot saved',(c['totalLoads'],c['totalCharges'],c['totalCollections'],c['outstandingReceivables'],c['closedBy']),(5,1050,400,650,'Ionne'))
    # later the same day: more work, close again -> snapshot updated (no owner password needed)
    await pick_staff(pg,'Maricel');await mark_paid(pg,'0088')
    await pg.click('#whoBtn');await pg.wait_for_selector('#csGo');check('shows already closed','Already closed today' in await pg.text_content('.md'),True)
    await pg.click('#csGo');await pg.wait_for_selector('.staffgrid button')
    c=await pg.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('laundry-tracker-local-v1')).closings;return Object.values(d)[0]})()")
    check('closing again updates it',(c['totalCollections'],c['outstandingReceivables'],c['closedBy']),(1050,0,'Maricel'))
    # owner sees it in Reports
    await pg.click('.owner-btn');await pg.click('#lkGo');await pg.fill('#opin','1234');await pg.click('#opf button.pri');await pg.wait_for_selector('#kDay')
    await pg.goto(LOCAL+'#reports');await pg.wait_for_timeout(500);check('report shows the closing','Closed' in await pg.text_content('#rpC') and 'Maricel' in await pg.text_content('#rpC'),True)
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
