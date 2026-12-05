import asyncio, json, subprocess
from playwright.async_api import async_playwright

SITE='https://31to.github.io/threeone/'
DB='https://threeone-room-default-rtdb.asia-southeast1.firebasedatabase.app/crew31'
OUT='/workspace/threeone-deploy-notes/'
LATE='서우맘'
SECRET='나둥이'

def dbget(p):
    r = subprocess.run(['curl','-s',f'{DB}/{p}.json'], capture_output=True, text=True)
    try:
        return json.loads(r.stdout) if r.stdout.strip() else None
    except Exception:
        return 'RAW:'+r.stdout[:200]

async def new_page(browser, tag, logs):
    ctx = await browser.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = await ctx.new_page()
    pg.on('console', lambda m: logs.append(f'[{tag}][{m.type}] {m.text}') if m.type in ('error','warning') else None)
    pg.on('pageerror', lambda e: logs.append(f'[{tag}][pageerror] {e}'))
    await pg.goto(SITE, wait_until='domcontentloaded')
    await pg.wait_for_timeout(1000)
    return ctx, pg

async def login_admin(pg):
    await pg.click('#tabAdmin')
    await pg.fill('#loginPw', 'admin1234')
    await pg.click('#loginSectionAdmin button.login-btn')
    await pg.wait_for_function("document.getElementById('app').style.display==='flex'", timeout=20000)
    await pg.wait_for_timeout(2000)

async def login_member(pg, name):
    await pg.fill('#loginName', name)
    await pg.click('#loginSectionMember button.login-btn')
    await pg.wait_for_function("document.getElementById('app').style.display==='flex'", timeout=20000)
    await pg.wait_for_timeout(3500)

async def popup_state(pg):
    return await pg.evaluate("""(()=>{const p=document.getElementById('latePopup');
      return {display:p?p.style.display:null, title:(document.getElementById('latePopupTitle')||{}).textContent,
              desc:(document.getElementById('latePopupDesc')||{}).innerText, dept:(typeof _currentDept!=='undefined'?_currentDept:null)};})()""")

async def main():
    logs=[]; res={}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=['--no-sandbox'])
        res['ovs_start']=dbget('passionOverrides')

        # A. 대조군: 서우맘(지각) · 지정 없음 → 지각 안내 팝업
        ctx1, pg1 = await new_page(browser,'A-late-base',logs)
        await login_member(pg1, LATE)
        res['A_base']=await popup_state(pg1)
        await pg1.screenshot(path=OUT+'verify-1205-A-base-late.png')
        await pg1.evaluate("logout()"); await pg1.wait_for_timeout(1000); await ctx1.close()

        # B. 관리자: 면제 + 시크릿 대상 지정
        ctx2, pg2 = await new_page(browser,'B-admin',logs)
        await login_admin(pg2)
        await pg2.evaluate("goTab('status')"); await pg2.wait_for_timeout(3500)
        await (await pg2.query_selector('#passionPanel_g1')).screenshot(path=OUT+'verify-1205-B1-panel-g1.png')
        await pg2.locator('#passionPanel_g1 button:text-is("면제")').first.click()
        await pg2.wait_for_timeout(1200)
        res['B_ovs_after_exclude']=dbget('passionOverrides')
        await (await pg2.query_selector('#passionPanel_g1')).screenshot(path=OUT+'verify-1205-B2-panel-g1-excluded.png')
        await pg2.click('#statusTab_g3'); await pg2.wait_for_timeout(3000)
        await (await pg2.query_selector('#passionPanel_g3')).screenshot(path=OUT+'verify-1205-B3-panel-g3.png')
        await pg2.fill('#passionSearch_g3', SECRET); await pg2.wait_for_timeout(500)
        await pg2.locator('#passionCands_g3 button').first.click()
        await pg2.wait_for_timeout(1200)
        res['B_ovs_after_include']=dbget('passionOverrides')
        await (await pg2.query_selector('#passionPanel_g3')).screenshot(path=OUT+'verify-1205-B4-panel-g3-included.png')
        await pg2.screenshot(path=OUT+'verify-1205-B5-status-g3-full.png')

        # C. 서우맘(면제) → 팝업 없음
        ctx3, pg3 = await new_page(browser,'C-excluded',logs)
        await login_member(pg3, LATE)
        res['C_excluded']=await popup_state(pg3)
        await pg3.screenshot(path=OUT+'verify-1205-C-excluded-no-popup.png')
        await pg3.evaluate("logout()"); await pg3.wait_for_timeout(1000); await ctx3.close()

        # D. 나둥이(시크릿 지정) → 시크릿 탭에서 팝업
        ctx4, pg4 = await new_page(browser,'D-secret',logs)
        await login_member(pg4, SECRET)
        res['D_before_switch']=await popup_state(pg4)
        await pg4.evaluate("selectGroup('g3')"); await pg4.wait_for_timeout(700)
        locked = await pg4.evaluate("document.getElementById('groupLockModal')?.classList.contains('modal') || document.getElementById('groupLockModal')?.classList.contains('active') || false")
        if locked:
            await pg4.fill('#lockPwInput','3131')
            await pg4.click('#groupLockModal button:has-text("확인")')
        await pg4.wait_for_timeout(4000)
        res['D_secret']=await popup_state(pg4)
        await pg4.screenshot(path=OUT+'verify-1205-D-secret-include-popup.png')
        await pg4.evaluate("logout()"); await pg4.wait_for_timeout(1000); await ctx4.close()

        # E. 정리: 관리자 화면에서 면제취소/해제 → DB 비움
        await pg2.bring_to_front()
        await pg2.evaluate("goTab('status')"); await pg2.wait_for_timeout(3000)
        await pg2.click('#statusTab_g1'); await pg2.wait_for_timeout(2500)
        n1 = await pg2.locator('#passionPanel_g1 button:text-is("면제취소")').count()
        for _ in range(n1):
            await pg2.locator('#passionPanel_g1 button:text-is("면제취소")').first.click(); await pg2.wait_for_timeout(900)
        await pg2.click('#statusTab_g3'); await pg2.wait_for_timeout(2000)
        n2 = await pg2.locator('#passionPanel_g3 button:text-is("해제")').count()
        for _ in range(n2):
            await pg2.locator('#passionPanel_g3 button:text-is("해제")').first.click(); await pg2.wait_for_timeout(900)
        res['E_ovs_after_cleanup']=dbget('passionOverrides')
        res['E_counts']={'면제취소누름':n1,'해제누름':n2}
        await pg2.screenshot(path=OUT+'verify-1205-E-after-cleanup.png')
        await pg2.evaluate("logout()"); await pg2.wait_for_timeout(1200)
        await ctx2.close()

        res['console']=logs
        await browser.close()
    print(json.dumps(res, ensure_ascii=False, indent=1))

asyncio.run(main())
