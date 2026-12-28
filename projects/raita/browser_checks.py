from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as pw:
    b=pw.chromium.launch()
    t=b.new_page()
    errors=[]
    t.on("pageerror",lambda e: errors.append(str(e)))
    t.on("console",lambda m: print(m.text) if m.type=='error' else None)
    for w in (360,390,1280):
        t.set_viewport_size(dict(width=w,height=850))
        t.goto(Path("site/farmers/index.html").resolve().as_uri())
        t.click('#example',timeout=2000)
        assert '250' in t.inner_text("#result"), (errors,t.inner_text("#result"))
        assert t.evaluate("document.body.scrollWidth") <= w
        t.click("#language")
        assert "Buyer A" in t.inner_text("#result")
        assert t.evaluate("document.body.scrollWidth") <= w
        t.select_option("#unit","1")
        assert t.input_value('#priceA') == '24.00' and '250' in t.inner_text('#result')
        t.fill("#priceA","24")
        t.fill("#priceB","26")
        assert "250" in t.inner_text("#result")
        t.click("#reset")
        assert not t.input_value("#kg")
        for q,expected in json.load(open("projects/raita/cases.json")):
            t.fill("#question",q)
            t.click("#ask")
            assert t.evaluate("q=>match(q)",q)==expected
            assert t.locator("#cards article").count()==len(expected)
        assert not errors,errors
        print(w,"passed")
    b.close()
