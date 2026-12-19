"""Local browser checks. Runs a temporary loopback server on port 8517."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright

URL="http://127.0.0.1:8517"
ROOT=Path(__file__).resolve().parents[1]/"docs/screenshots"
pages=["Executive overview","Employee experience","Longitudinal trends","Retention insights",
       "AI feedback analysis","Research & measurement","Data privacy & governance"]
names=["overview","experience","trends","retention","feedback","measurement","governance"]


def wait(page):
    page.locator(".foot").wait_for(timeout=8000)
    page.wait_for_timeout(480)
    assert not page.locator('[data-testid="stException"]').count()
    assert not page.locator('[data-testid="stDownloadButton"]').count()


def menu(page):
    return page.locator('[data-testid="stSidebar"]')


def visit(page,i,mobile):
    if mobile:
        toggle=page.locator('[data-testid="stExpandSidebarButton"]')
        if toggle.is_visible():
            toggle.click()
        else:
            print("mobile header",page.locator("header").inner_text(),page.locator("header button").count())
    credit=menu(page).locator(".source")
    assert "Chinyere E. Ugwuanyi" in credit.inner_text()
    assert credit.locator("a").count()==2
    menu(page).locator('.stButton button').nth(i).click(timeout=3500)
    page.get_by_role("heading",name=pages[i],exact=True).wait_for(timeout=5000)
    if mobile:
        close=page.locator('button[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapseButton"] button')
        if menu(page).get_attribute("aria-expanded")=="true" and close.is_visible():
            close.click()
        if menu(page).get_attribute("aria-expanded")=="true":
            page.mouse.click(375,280)
        page.wait_for_timeout(300)
        assert page.locator('[data-testid="stExpandSidebarButton"]').is_visible()
    wait(page)


def check(page, i):
    if i==6:
        about=page.locator(".about")
        assert "fictional organization" in about.inner_text()
        assert "Chinyere E. Ugwuanyi" in about.inner_text()
        assert about.locator("a").count()==2
    charts = page.locator(".js-plotly-plot")
    assert charts.count()==[1,0,1,1,1,0,0][i]
    for chart in charts.all():
        assert chart.locator("svg.main-svg").count()
        assert chart.evaluate("e=>e.clientWidth>240")
    assert not page.locator('[data-testid="stMain"]').evaluate("e=>e.scrollWidth>e.clientWidth+2")
    for t in page.locator(".sheet:visible").all():
        if page.viewport_size["width"]>=1440:
            assert t.evaluate("e=>e.scrollWidth<=e.clientWidth+1"),i
        assert t.evaluate("""e=>{if(e.clientWidth>=e.scrollWidth)return true;
            e.scrollLeft=e.scrollWidth; const ok=e.scrollLeft>0; e.scrollLeft=0; return ok}""")
    assert not re.search(r"EMP[0-9]+|NaN|Traceback",page.locator('[data-testid="stMain"]').inner_text())


def exercise(page,i):
    if i in (0,2,3,4):
        plot=page.locator(".js-plotly-plot")
        mark=plot.locator(".trace .point path" if i in (0,4) else ".trace path.point").first
        mark.scroll_into_view_if_needed()
        box=mark.bounding_box()
        page.mouse.move(box["x"]+box["width"]/2,box["y"]+box["height"]/2)
        tooltip=plot.locator(".hoverlayer .hovertext").first
        tooltip.wait_for(state="visible")
        assert ("95% CI" if i in (2,3) else "%") in tooltip.text_content()
        page.mouse.move(1,1)
    if i==0:
        page.locator(".pointRow").first.focus()
        page.wait_for_timeout(300)
        assert page.locator(".pointRow .detail").first.evaluate("e=>getComputedStyle(e).opacity=='1'")
    cases={0:(0,"2,246"),1:(0,"2235"),2:(1,"1306"),4:(1,"Mixed"),5:(0,"1989")}
    if i in cases:
        index,value=cases[i]
        buttons=page.locator('[data-testid="stButtonGroup"] button')
        buttons.nth(index).click()
        wait(page)
        assert value in page.locator('[data-testid="stMain"]').inner_text()
        buttons.nth(1-index).click()
        wait(page)
        check(page,i)


def capture(page,i,width,height,mobile):
    folder = ROOT/"mobile" if mobile else ROOT
    path=folder/(names[i]+".png")
    # Streamlit scrolls an inner container. Extend viewport only after checking
    # the original device size, keeping width identical for full-page capture.
    total=page.locator('[data-testid="stMain"]').evaluate("e=>e.scrollHeight")
    page.set_viewport_size({"width":width,"height":max(height,total+8)})
    page.wait_for_timeout(350)
    page.locator('[data-testid="stMain"]').evaluate("e=>e.scrollTop=0")
    page.screenshot(path=str(path))
    page.set_viewport_size({"width":width,"height":height})
    page.wait_for_timeout(250)


def main():
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel="chrome",headless=True)
        for width,height in [(1440,900),(390,844)]:
            mobile=width<800
            page=browser.new_page(viewport={"width":width,"height":height})
            page.set_default_timeout(6000)
            page.goto(URL)
            wait(page)
            try:
                for i,name in enumerate(names):
                    if i:
                        visit(page,i,mobile)
                    check(page,i)
                    page.mouse.move(1,1)
                    capture(page,i,width,height,mobile)
                    exercise(page,i)
                    print(width,name,"OK",flush=True)
                visit(page,0,mobile)
            except Exception:
                page.screenshot(path="/private/tmp/meridian-error.png")
                print(page.locator("body").inner_text()[:800])
                print(page.locator("header").inner_html()[:1200])
                raise
            print("Navigation complete",width,flush=True)
            page.close()
        browser.close()


if __name__=="__main__":
    import sys, subprocess, time
    server = subprocess.Popen([sys.executable,"-B","-m","streamlit","run","main.py",
                               "--server.address","127.0.0.1","--server.port","8517"],
                              cwd=ROOT.parents[1]/"app")
    try:
        time.sleep(1.5)
        assert server.poll() is None
        main()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
