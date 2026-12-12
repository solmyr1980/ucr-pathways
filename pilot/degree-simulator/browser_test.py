"""Browser regression checks for the exact static tree served by Pages.

Run after building the site. Install Python Playwright and its Chromium, or
supply --chromium /path/to/chrome. Optional --axe accepts a local axe.min.js.
Use --screenshots /path/outside/repo for the visual review set.
"""
import argparse
import json
import re
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SUBJECTS = ('econ', 'neuro', 'soc', 'ai', 'env', 'film')
PREFS = ('new', 'equal', 'psych')
CARDS = '#grid button.course[data-code]'
ANIMATING = """() => document.getAnimations().some(a =>
    a.playState === 'running' && a.effect.getTiming().duration > 5)"""


@contextmanager
def local_site():
    """Use a project subpath so root-relative URLs fail in the test too."""
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if not path.startswith(('/ucr-pathways/degree-simulator/', '/ucr-pathways/assets/')):
                self.send_error(404)
                return
            self.path = self.path.removeprefix('/ucr-pathways')
            super().do_GET()

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), lambda *a: Handler(*a, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/ucr-pathways/degree-simulator/'
        finally:
            server.shutdown()


def settle(page):
    page.wait_for_function(f'() => !({ANIMATING})()')


def audit(page, label, options=None):
    """Check overflow and target geometry in the rendered document."""
    issues = page.evaluate("""() => {
        const failures = [];
        if (document.documentElement.scrollWidth > innerWidth + 1)
            failures.push('page scrolls horizontally');
        const table = document.querySelector('#score-table');
        const chart = table.getBoundingClientRect();
        const story = document.querySelector('.story').getBoundingClientRect();
        const right = getComputedStyle(table).overflowX === 'visible'
            ? Math.max(chart.right, chart.left + table.scrollWidth) : chart.right;
        if (right > story.left + 1 && chart.top < story.bottom && chart.bottom > story.top)
            failures.push('table overlaps explanation');
        for (const cell of table.querySelectorAll('td, th'))
            if (cell.scrollWidth > cell.clientWidth + 1)
                failures.push('overflow in score cell ' + cell.innerText);
        const q = 'button, input, summary, h1, .course *, #verdict, #explain';
        for (const e of document.querySelectorAll(q)) {
            const box = e.getBoundingClientRect();
            if (!box.width || !box.height || (box.width <= 1 && box.height <= 1)) continue;
            const name = e.id || e.textContent.trim().slice(0, 60);
            const style = getComputedStyle(e);
            if (box.left < -1 || box.right > innerWidth + 1 ||
                style.overflowX !== 'visible' && e.clientWidth > 0 && e.scrollWidth > e.clientWidth + 1 ||
                style.overflowY !== 'visible' && e.clientHeight > 0 && e.scrollHeight > e.clientHeight + 1)
                failures.push('overflow in ' + name);
            if (e.matches('button, input, summary') && Math.min(box.width, box.height) < 24)
                failures.push('small target ' + name);
        }
        return failures;
    }""")
    if options and options.screenshots:
        if page.evaluate('navigator.maxTouchPoints > 0'):
            page.wait_for_timeout(300)  # Let Chromium's native tap highlight disappear.
        page.screenshot(path=options.screenshots / f'{label}.png',
                        full_page=not page.locator('#details').is_visible())
    assert not issues, (label, issues)
    if options and options.axe:
        if not page.evaluate('() => !!window.axe'):
            page.add_script_tag(path=str(options.axe))
        violations = page.evaluate("""async () => {
            const tags = ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'];
            const report = await axe.run({runOnly: {type:'tag', values:tags}});
            return report.violations.map(v => [v.id, v.nodes[0].target, v.nodes[0].failureSummary]);
        }""")
        assert not violations, (label, violations)


def check_plan(page, data, key=None, *, comparing=False, year=None):
    """Compare visible cards and figures with the independently verified data."""
    case = data['cases'][key] if key else None
    plan = data['plans'][case['plan'] if case and not comparing else 0]
    codes = [c for term in plan for c in term]
    if year:
        codes = codes[(year - 1) * 8:year * 8]
    view = page.evaluate("""cards => {
        const text = id => document.getElementById(id)?.innerText.trim();
        const stats = prefix => ['n','advanced','depth'].map(k => text(prefix + '-' + k));
        const active = s => document.querySelector(s + '[aria-pressed=true]');
        return {
            courses: [...document.querySelectorAll(cards)].filter(e => e.offsetWidth)
                .map(e => [e.dataset.code, e.innerText]),
            labels: [...document.querySelectorAll(cards)].map(e => e.getAttribute('aria-label')),
            locked: [...document.querySelectorAll('#grid .term.locked .course')].map(e => e.dataset.code),
            numbers: [stats('psych'), stats('other'), stats('psych-was'), stats('other-was')],
            kept: text('kept'), term: document.querySelector('#semester').value,
            interest: active('[data-interest]')?.dataset.interest,
            preference: active('[data-pref]')?.dataset.pref,
            verdict: text('verdict'), explanation: text('explain'), goal: text('goal'),
            fit: document.querySelector('.fit').innerText,
            same: !document.querySelector('#same').hidden, match: !document.querySelector('#match').hidden
        };
    }""", CARDS)
    assert [row[0] for row in view['courses']] == codes, (key, year, view['courses'], codes)
    assert 'Fits in six semesters' in view['fit']
    for code, text in view['courses']:
        assert ' '.join(data['courses'][code]['name'].split()) in ' '.join(text.split()), (key, code, text)
    original = {code: i for i, row in enumerate(data['plans'][0]) for code in row}
    for i, row in enumerate(plan):
        for j, code in enumerate(row):
            change = ('Completed' if i < int(view['term']) else 'Added' if code not in original else
                      'Planned' if i == original[code] else f'Moved from semester {original[code]+1}')
            assert change in view['labels'][4*i+j], (key, code, change)
    if case:
        field, completed, pref = key.split('-')
        assert [view.get(k) for k in ('interest', 'term', 'preference')] == [field, completed, pref], view
        assert view['locked'] == [c for t in plan[:int(completed)] for c in t], (key, view)
        assert view['verdict'] and view['explanation'], (key, view)
        assert view['goal'] == ('Goal met' if case['met'] else 'Different balance'), (key, view)
        matching = sum(data['cases'][f'{field}-{completed}-{p}']['plan'] == case['plan'] for p in PREFS)
        assert view['same'] == view['match'] == (matching > 1), key
        assert view['kept'] == str(case['kept']), (key, view['kept'])
        for actual, expected in zip(view['numbers'], [case['psych'], case['other'],
                                      data['baseline']['psych'], data['baseline'][field]]):
            assert actual == [str(expected[k]) for k in ('n', 'advanced', 'depth')], (key, actual, expected)
    else:
        assert view['term'] == '2' and not view.get('interest') and view['preference'] == 'new', view


def tab_to(page, selector, limit=40):
    for _ in range(limit):
        page.keyboard.press('Tab')
        if page.evaluate('(s) => document.activeElement.matches(s)', selector):
            assert page.evaluate("""() => {
                const c = getComputedStyle(document.activeElement);
                return c.outlineStyle !== 'none' || c.boxShadow !== 'none';
            }"""), f'Missing visible keyboard focus on {selector}'
            return
    raise AssertionError(f'Could not tab to {selector}')


def desktop(page, data, options):
    check_plan(page, data)
    audit(page, 'desktop-start', options)
    live = page.locator('#announcement[aria-live="polite"]')
    previous = live.text_content()
    tab_to(page, '[data-interest=econ]')
    page.keyboard.press('Enter')
    assert page.evaluate(ANIMATING), 'Expected a visible course transition'
    settle(page)
    check_plan(page, data, 'econ-2-new')
    assert live.text_content().strip() and live.text_content() != previous
    audit(page, 'desktop-econ-2', options)
    tab_to(page, '#semester')
    page.keyboard.press('ArrowRight')
    page.keyboard.press('ArrowRight')
    settle(page)
    check_plan(page, data, 'econ-4-new')
    tab_to(page, '[data-pref=equal]')
    page.keyboard.press('Space')
    settle(page)
    key = 'econ-4-equal'
    check_plan(page, data, key)
    audit(page, 'desktop-econ-4-equal', options)
    assert page.locator('#same').is_visible()

    # Momentary comparison must restore the revised plan even if released away.
    page.locator('#hold').hover()
    page.mouse.down()
    settle(page)
    check_plan(page, data, key, comparing=True)
    page.mouse.move(15, 15)
    page.mouse.up()
    settle(page)
    check_plan(page, data, key)
    page.locator('#compare').focus()
    for active in (True, False):
        page.keyboard.press('Space')
        settle(page)
        assert page.locator('#compare').get_attribute('aria-pressed') == str(active).lower()
        check_plan(page, data, key, comparing=active)
    tab_to(page, CARDS)
    card = page.locator(CARDS + ':focus')
    code = card.get_attribute('data-code')
    page.keyboard.press('Enter')
    dialog = page.locator('#details')
    assert dialog.is_visible() and code in dialog.inner_text()
    assert dialog.evaluate('e => e.contains(document.activeElement)')
    page.keyboard.press('Escape')
    assert not dialog.is_visible() and card.get_attribute('data-code') == code
    page.locator('#try-film').click()
    settle(page)
    check_plan(page, data, 'film-4-equal')
    page.locator('[data-interest=econ]').click()

    # A burst of changes while animations are underway must end in the last plan.
    page.locator('#semester').evaluate("""s => {
        for (const t of [5, 1, 4, 3, 5, 2, 1]) {
            s.value = t; s.dispatchEvent(new Event('input', {bubbles:true}));
        }
    }""")
    settle(page)
    check_plan(page, data, 'econ-1-equal')
    page.locator('#reset').click()
    settle(page)
    check_plan(page, data)
    # Unlike economics at semester four, this balance adjustment changes the schedule.
    page.locator('[data-interest=env]').click()
    settle(page)
    check_plan(page, data, 'env-2-new')
    page.locator('[data-pref=equal]').click()
    settle(page)
    check_plan(page, data, 'env-2-equal')
    audit(page, 'desktop-env-2-equal', options)
    page.get_by_role('button', name='How we count').click()
    assert all(level in page.locator('#details').inner_text() for level in
               ('Explore', 'Develop', 'Focus', 'Specialize'))
    page.get_by_role('button', name='Close').click()


def matrix(page, data, options):
    page.emulate_media(reduced_motion='reduce')
    visited = set()
    seen = set()
    for field in SUBJECTS:
        page.locator(f'[data-interest={field}]').click()
        for term in (2, 4, 5, 3, 1):
            page.locator('#semester').fill(str(term))
            for pref in PREFS:
                key = f'{field}-{term}-{pref}'
                page.locator(f'[data-pref={pref}]').click()
                assert not page.evaluate(ANIMATING), f'Motion under reduced motion: {key}'
                check_plan(page, data, key)
                audit(page, key)
                visited.add(key)
                for code in page.locator(CARDS).evaluate_all('cards => cards.map(c => c.dataset.code)'):
                    if code in seen:
                        continue
                    seen.add(code)
                    page.locator(f'{CARDS}[data-code="{code}"]').click()
                    detail = page.locator('#details').inner_text()
                    info = data['courses'][code]
                    assert code in detail and info['name'] in detail, (code, detail)
                    for field_name in ('why', 'description'):
                        assert ' '.join(info[field_name].split()) in ' '.join(detail.split()), (code, field_name)
                    if info['preq'] and info['preq'] != 'NONE':
                        prereq = info['preq']
                        assert prereq in detail or data['courses'][prereq]['name'] in detail, (code, detail)
                    assert re.search(r'prerequisite|requires|prior study', detail, re.I), (code, detail)
                    page.keyboard.press('Escape')
                if key == 'ai-5-new':
                    audit(page, 'desktop-ai-5', options)
    assert len(visited) == 90 and visited == set(data['cases'])
    assert seen == set(data['courses']), set(data['courses']) - seen
    print(f'{len(visited)} control combinations and {len(seen)} course dialogs checked.')


def touch(page, data, options):
    page.locator('#start-econ').tap()
    check_plan(page, data, 'econ-2-new', year=2)
    page.locator('[data-interest=env]').tap()
    page.locator('#semester').fill('1')
    key = 'env-1-new'
    for year in (1, 2, 3):
        page.locator(f'button[data-year="{year}"]').tap()
        check_plan(page, data, key, year=year)
    audit(page, 'phone-year-3', options)
    page.locator('#compare').tap()
    check_plan(page, data, key, year=3, comparing=True)
    page.locator('#compare').tap()
    course = page.locator(CARDS + ':visible').last
    code = course.get_attribute('data-code')
    course.tap()
    assert code in page.locator('#details').inner_text()
    audit(page, 'phone-course', options)
    page.keyboard.press('Escape')
    page.locator('[data-interest=ai]').tap()
    page.locator('#semester').fill('5')
    for width, height in [(320, 680), (768, 1024), (820, 1024), (1024, 768), (1280, 800), (390, 844)]:
        page.set_viewport_size({'width': width, 'height': height})
        # A matchMedia change is delivered after the new viewport has been set.
        page.wait_for_function("n => document.querySelectorAll('#grid .year:not([hidden])').length === n",
                               arg=1 if width <= 800 else 3)
        year = None
        if width <= 800:
            year = 3
            page.locator('button[data-year="3"]').tap()
        check_plan(page, data, 'ai-5-new', year=year)
        audit(page, f'resize-{width}', options)
    page.locator('#reset').tap()
    page.locator('button[data-year="1"]').tap()
    check_plan(page, data, year=1)
    audit(page, 'phone-start', options)


def scaled(page, data, options, zoom):
    """Distinguish desktop page zoom from text-only scaling at a fixed width."""
    page.locator('[data-interest=env]').click()
    if zoom:
        # 1440 × 960 at 200% desktop zoom has a 720 × 480 CSS viewport at 2 dppx.
        assert page.evaluate('innerWidth === 720 && innerHeight === 480 && devicePixelRatio === 2')
    else:
        page.evaluate("document.documentElement.style.fontSize = '200%'")
        assert page.evaluate("getComputedStyle(document.documentElement).fontSize === '32px'")
    for width in ([720] if zoom else [1440, 390]):
        if not zoom:
            page.set_viewport_size({'width': width, 'height': 960 if width == 1440 else 844})
        page.evaluate('() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))')
        year = None
        if page.locator('#overview').is_visible():
            year = 3
            page.locator('button[data-year="3"]').click()
        check_plan(page, data, 'env-2-new', year=year)
        audit(page, 'zoom-desktop-200' if zoom else f'text-{width}-200', options)


def exercise(browser, url, data, options, mode):
    errors, requests = [], []
    phone, zoom = mode == 'phone', mode == 'zoom'
    w, h = (390, 844) if phone else (720, 480) if zoom else (1440, 960)
    page = browser.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2 if zoom else 1,
                            has_touch=phone, is_mobile=phone,
                            reduced_motion='no-preference' if mode == 'desktop' else 'reduce')
    page.set_default_timeout(5000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errors.append((r.url, r.failure)))
    page.on('response', lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
    page.on('request', lambda r: requests.append((r.method, r.url, r.resource_type)))
    page.on('websocket', lambda s: errors.append(('unexpected socket', s.url)))
    try:
        page.goto(url, wait_until='networkidle')
        page.locator(CARDS).first.wait_for(state='attached')
        assert 'What if you change your mind?' in ' '.join(page.locator('h1').inner_text().split())
        assert 'ucr pathways' not in page.locator('body').inner_text().lower()
        assert page.locator('button[data-interest]').count() == 6
        assert page.locator('button[data-pref]').count() == 3
        assert page.locator('#semester').evaluate("e => e.type === 'range' && e.min === '1' && e.max === '5'")
        fonts = page.evaluate("async () => [...await document.fonts.ready].filter(f => f.status === 'loaded').map(f => f.family)")
        assert {'IvyMode', 'Inter'} <= set(fonts), fonts
        assert page.evaluate('() => [...document.images].every(i => i.complete && i.naturalWidth)')
        assert not errors, errors
        count = len(requests)
        if phone:
            touch(page, data, options)
        elif mode == 'desktop':
            desktop(page, data, options)
            matrix(page, data, options)
        else:
            scaled(page, data, options, zoom)
        assert all(m == 'GET' and u.startswith(url.split('/degree-simulator/')[0] + '/')
                   for m, u, _ in requests), requests
        # axe-core also measures text using alternate weights from the shared brand CSS.
        extra = [r for r in requests[count:] if not (options.axe and r[2] == 'font')]
        assert not extra, ('Unexpected request after initial load', extra)
        assert not errors, errors
    finally:
        if errors:
            print('Page errors:', errors)
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--screenshots', type=Path)
    parser.add_argument('--axe', type=Path)
    options = parser.parse_args()
    if options.screenshots:
        options.screenshots.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / 'degree-simulator/plans.json').read_text(encoding='utf-8'))
    with local_site() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=options.chromium)
        print(f'Chromium {browser.version}')
        for mode in ('desktop', 'phone', 'zoom', 'text'):
            exercise(browser, url, data, options, mode)
        browser.close()
    print('Desktop, touch, keyboard, rapid changes, motion, comparison, reset, zoom, text and assets passed.')
    if options.axe:
        print('No automated axe WCAG A/AA violations in the audited views.')


if __name__ == '__main__':
    main()
