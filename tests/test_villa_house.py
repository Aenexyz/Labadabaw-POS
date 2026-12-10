"""Villa / House laundry buttons: loads count for the gas tank, not for sales."""
import asyncio
from playwright.async_api import async_playwright
from helpers import *
LEVELS="[...document.querySelectorAll('#gasC figure[data-left]')].map(f=>+f.dataset.left)"
async def enter(pg,kind,n):
  await pg.click(f'[data-int="{kind}"]');await pg.wait_for_selector('#inQ');await pg.fill('#inQ',str(n));await pg.click('#inf button.go');await pg.wait_for_timeout(300)
async def main():
  async with async_playwright() as p:
    b,pg=await new_page(p,1280,1000);await setup_local(pg)
    check('staff sees both buttons',(await pg.text_content('[data-int="Villa"]'),await pg.text_content('[data-int="House"]')),('Villa Laundry','House Laundry'))
    await owner_login(pg)
    two=await pg.evaluate("(()=>{const d=new Date(Date.now()-864e5);const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T08:00'})()")
    await pg.click('#gasNew');await pg.wait_for_selector('#gnD');await pg.fill('#gnD',two);await pg.click('#gnf button.go');await pg.wait_for_timeout(300)
    check('owner sees both buttons too',await pg.locator('[data-int]').count(),2)
    await staff_login(pg,'Ana')
    await add_order(pg,'0001','Juan',loads=2)
    await enter(pg,'Villa',3);check('box shows today total','Total today3 loads' in await pg.text_content('#inL'),True)
    check('staff cannot remove entries',await pg.locator('[data-rmi]').count(),0);await pg.keyboard.press('Escape')
    await enter(pg,'House',2);await pg.keyboard.press('Escape')
    await owner_login(pg);await pg.wait_for_selector('#gasC figure');await pg.wait_for_timeout(400)
    check('gas: 2 sold loads + 3 villa + 2 house = 7 used',await pg.evaluate(LEVELS),[213])
    check("sales only count the job order (₱400)",'Sales₱400.00' in await pg.text_content('#kDay') and 'Loads2' in await pg.text_content('#kDay'),True)
    await pg.goto(LOCAL+'#reports');await pg.wait_for_timeout(700);t=await pg.text_content('#rpTot')+await pg.text_content('#rpL')
    check('report lists villa/house loads as no charge','Villa loads (no charge) 3' in t and 'House loads (no charge) 2' in t and 'Total charges₱400.00' in t,True)
    # owner removes the villa entry
    await enter(pg,'Villa',1);await pg.wait_for_selector('[data-rmi]');n=await pg.locator('[data-rmi]').count();await pg.locator('[data-rmi]').first.click();await pg.wait_for_timeout(300)
    check('owner can remove an entry',await pg.locator('[data-rmi]').count(),n-1);await pg.keyboard.press('Escape')
    check('no page errors',pg.errs,[]);await b.close()
asyncio.run(main())
