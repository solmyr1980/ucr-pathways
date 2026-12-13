"""Exercise multi-subject starts, switching and step-by-step changes in the real UI."""
import argparse
import json
from playwright.sync_api import sync_playwright
from ui_test import local_site, ROOT, geometry, settle, CARDS, WATCH

def exercise(browser, url, options, width):
    mobile = width <= 800
    context = browser.new_context(viewport={'width':width,'height':840},has_touch=mobile,
                                  is_mobile=mobile,reduced_motion='reduce')
    page = context.new_page()
    page.add_init_script('(' + WATCH + ')()')
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_default_timeout(6000)
    page.goto(url,wait_until='networkidle')
    page.locator('#welcome').wait_for()
    if not options.axe: context.set_offline(True)
    def click(q):
        loc = page.locator(q)
        if mobile: loc.tap()
        else: loc.click()
    def choose(key):
        click(f'[data-start={key}]')
    def snap(label):
        geometry(page,f'{width}-{label}',options)
    def plan():
        settle(page)
        cards = page.locator(CARDS).evaluate_all('cards=>cards.map(b=>b.dataset.code)')
        response = page.evaluate('observed.received.at(-1).result')
        assert cards == sum(response['plan'],[]) and len(set(cards)) == 24
        assert page.locator('#failure').is_hidden()
        return cards
    seed = json.loads((ROOT/'degree-lab/starts.json').read_text())
    assert page.locator('[data-start]').count() == 25
    assert page.locator('#build').is_disabled()
    if width == 1366:
        for key in seed:
            choose(key)
            click('#build')
            assert plan() == sum(seed[key]['plan'],[])
            direct = int(page.locator(f'[data-stat={key}] .total').inner_text())
            assert direct == seed[key]['selected'] > 0, (key, direct)
            assert direct <= seed[key]['feasible'] <= seed[key]['available']
            assert page.locator('.locked').count() == 0
            click('#reset')
    for key in ['ECON','DATA','HIST','COMM']: choose(key)
    assert page.locator('[data-start]:disabled').count() == 21
    snap('picked')
    click('[data-clear=HIST]')
    choose('COMM')
    click('#build')
    base = plan()
    assert page.locator('[data-stat]').count() == 2
    assert page.locator('#stats .baseline').first.is_hidden()
    snap('joint')
    click('#why')
    assert seed['DATA']['question'] in page.locator('#details').inner_text()
    click('#details .close')
    click('[data-field=DATA][data-priority=secondary]')
    base = plan()
    click('#advance')
    assert plan() == base
    click('#add')
    click('[data-add=PSYC]')
    changed = plan()
    assert changed[:8] == base[:8] and changed != base
    snap('revised')
    click('#compare')
    assert page.locator(CARDS).evaluate_all('bs=>bs.map(b=>b.dataset.code)') == base
    click('#compare')
    click('#advance')
    assert plan() == changed and page.locator('#semester').input_value() == '3'
    assert page.locator('#comparison').is_hidden()
    assert page.locator('#semester').get_attribute('min') == '3'
    click('[data-remove=ECON]')
    click('[data-remove=DATA]')
    click('#change-focus')
    click('[data-add=ECOL]')
    assert plan()[:12] == changed[:12]
    snap('continued')
    click('#back')
    assert plan() == changed
    click('#back')
    assert plan() == base and page.locator('.locked').count()==0
    click('#back')
    assert page.locator('[data-start][aria-pressed=true]').count() == 2
    click('#reset')
    assert page.locator('#build').is_disabled()
    assert not errors, errors
    context.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--chromium')
    parser.add_argument('--screenshots',type=type(ROOT))
    parser.add_argument('--axe',type=type(ROOT))
    args = parser.parse_args()
    if args.screenshots: args.screenshots.mkdir(parents=True,exist_ok=True)
    with local_site() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        for width in (1366,390,820,320):
            exercise(browser,url,args,width)
            print('Passed',width,flush=True)
        browser.close()
