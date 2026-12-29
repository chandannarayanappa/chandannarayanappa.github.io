from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as pw:
 b=pw.chromium.launch()
 t=b.new_page()
 errors=[]
 t.on("pageerror",lambda exc:errors.append(str(exc)))
 t.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
 t.set_default_timeout(2000)
 for width in (1440,390,320,768,820,1024):
  t.set_viewport_size(dict(width=width,height=880))
  t.emulate_media(reduced_motion="reduce")
  t.goto(Path('site/index.html').resolve().as_uri())
  assert t.evaluate('document.documentElement.scrollWidth')<=width
  t.click('[data-stage="1"]')
  assert t.text_content('#suggestion') == 'Other team'
  t.click('[data-stage="2"]')
  assert t.text_content('#decision') == 'Investigate'
  t.click('#advance')
  assert t.text_content('#suggestion') == 'Our team'
  t.click('a.primary')
  t.wait_for_url('**/index.html#experience')
  t.click('#pricing a')
  t.click('a[data-i="2"]')
  assert t.is_visible('#step2') and not t.is_visible('#step0')
  t.select_option('#permitted', 'A')
  assert t.inner_text('#verdict').startswith('Blocked')
  t.select_option('#proposed', 'A')
  assert t.inner_text('#verdict').startswith('Allowed')
  t.select_option('#permitted', '')
  t.select_option('#proposed', '')
  assert 'Correct deferral' in t.inner_text('#verdict')
  t.click('a.next')
  t.wait_for_url('**/index.html#pricing')
  t.click('a[href="work/triage.html#evaluation"]')
  assert '6 of 8' in t.inner_text('#finding')
  t.select_option('#gap', '0.5')
  assert '6 of 7' in t.inner_text('#finding')
  t.click('#evaluation summary')
  assert t.locator('#predictions li').count() == 12
  t.select_option('#corpus', 'eval')
  assert t.locator('#predictions li').count() == 24
  assert t.evaluate('document.documentElement.scrollWidth')<=width
  t.click('a.next')
  t.click('a[href="projects.html"]')
  t.wait_for_url('**/projects.html')
  assert t.evaluate('document.documentElement.scrollWidth')<=width
  for i in range(4):t.click('#step')
  assert 'duplicate' in t.inner_text('#story')
  t.click('#back')
  assert t.inner_text('#count')=='3 / 4'
  t.click('#step');t.click('#step')
  assert t.is_disabled('#back')
  for i in range(3): t.locator('.chips button').nth(i).click()
  assert t.inner_text('#team').lower()=='human review'
  t.fill('#question','card charged twice')
  assert t.inner_text('#team').lower()=='payments'
  t.click('.farm summary')
  with t.expect_download() as d:t.click('.cv')
  assert d.value.suggested_filename.endswith('.pdf')
  print('Pass',width)
 cases=json.load(open('checks/tickets.json'))
 assert not (t.evaluate('cases=>cases.filter(([q,team])=>predict(q).team!==team)',cases))
 assert not errors, errors
 b.close()
