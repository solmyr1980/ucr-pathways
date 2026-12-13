"""Exercise the actual page and worker under a Pages-style path in Chromium.

Examples from the repository root:
  python pilot/degree-lab/ui_test.py
  python pilot/degree-lab/ui_test.py --chromium /path/to/chrome \
    --screenshots /path/to/review --axe /path/to/axe.min.js
"""
import argparse
import json
import re
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PREFIX = '/ucr-pathways'
CARDS = '#grid button.course[data-code]'
READY = '#results[aria-busy="false"]'

# Pass messages through unchanged. Compare the public worker response to the
# rendered page, separately from the numerical reference checks.
WATCH = """() => {
    window.observed = {sent:[], received:[]};
    const OriginalWorker = window.Worker;
    window.Worker = class extends OriginalWorker {
        constructor(...args) {
            super(...args);
            this.addEventListener('message', e => observed.received.push(e.data));
        }
        postMessage(message, ...args) {
            observed.sent.push(structuredClone(message));
            super.postMessage(message, ...args);
        }
    };
}"""


@contextmanager
def local_site(fail_once=None, release=None):
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            nonlocal fail_once
            if fail_once and path.endswith('/' + fail_once):
                fail_once = None
                if release:
                    release.wait(10)
                self.send_error(503)
                return
            if not path.startswith((PREFIX + '/degree-lab/', PREFIX + '/assets/')):
                self.send_error(404)
                return
            self.path = self.path.removeprefix(PREFIX)
            super().do_GET()

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), lambda *a: Handler(*a, directory=ROOT)) as site:
        Thread(target=site.serve_forever, daemon=True).start()
        try:
            yield f'http://127.0.0.1:{site.server_port}{PREFIX}/degree-lab/'
        finally:
            site.shutdown()


def settle(page):
    page.locator(READY).wait_for(state='visible')
    assert not page.evaluate("""() => matchMedia('(prefers-reduced-motion: reduce)').matches &&
        document.getAnimations().some(a => a.playState === 'running' &&
            a.effect.getTiming().duration > 5 && a.effect.getTiming().iterations !== Infinity)""")
    page.wait_for_function("""() => !document.getAnimations().some(a =>
        a.playState === 'running' && a.effect.getTiming().iterations !== Infinity)""")


def geometry(page, label, options=None):
    """Catch clipped text, insufficient touch targets, and page overflow."""
    problems = page.evaluate("""() => {
        const errors = [];
        const scope = document.querySelector('dialog[open]') || document;
        if (document.documentElement.scrollWidth > innerWidth + 1)
            errors.push('horizontal page overflow');
        const nodes = [scope, ...scope.querySelectorAll(
            'button, .course *, [data-stat] *, input, select, summary, td, th, h1, h2, h3, p')];
        for (const e of nodes) {
            if (e === document) continue;
            const rect = e.getBoundingClientRect();
            if (rect.width <= 1 || rect.height <= 1) continue;
            const key = e.id || e.textContent.trim().slice(0, 60);
            const style = getComputedStyle(e);
            if (rect.left < -1 || rect.right > innerWidth + 1 ||
                e.clientWidth && style.overflowX !== 'visible' && e.scrollWidth > e.clientWidth + 1 ||
                ['hidden','clip'].includes(style.overflowY) && e.scrollHeight > e.clientHeight + 1)
                errors.push('clipped ' + key);
            if (e.matches('button, input, select, summary') && Math.min(rect.width, rect.height) < 24)
                errors.push('small target ' + key);
        }
        return errors;
    }""")
    if options and options.screenshots:
        if page.evaluate('navigator.maxTouchPoints > 0'):
            page.wait_for_timeout(300)  # Let the native tap highlight disappear.
        page.screenshot(path=options.screenshots / f'{label}.png',
                        full_page=not page.locator('dialog[open]').count())
    assert not problems, (label, problems)
    if options and options.axe:
        if not page.evaluate('() => !!window.axe'):
            page.add_script_tag(path=str(options.axe))
        failures = page.evaluate("""async () => {
            const tags = ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'];
            const report = await axe.run({runOnly:{type:'tag', values:tags}});
            return report.violations.map(v => [v.id,v.nodes[0].target,v.nodes[0].failureSummary]);
        }""")
        assert not failures, (label, failures)


def tab_to(page, selector, limit=65):
    for _ in range(limit):
        page.keyboard.press('Tab')
        if page.evaluate('(q) => document.activeElement.matches(q)', selector):
            assert page.evaluate("""() => {
                const c = getComputedStyle(document.activeElement);
                return c.outlineStyle !== 'none' || c.boxShadow !== 'none';
            }"""), f'Missing visible keyboard focus for {selector}'
            return
    raise AssertionError(f'Cannot reach {selector} using Tab')


def add(page, subject, touch=False):
    press = 'tap' if touch else 'click'
    getattr(page.locator('#add'), press)()
    page.locator('#picker').wait_for()
    getattr(page.locator(f'button[data-add="{subject}"]'), press)()
    page.locator('#picker').wait_for(state='hidden')
    settle(page)


def show_courses(page, data, plan, year=None):
    flat = [c for term in plan for c in term]
    if year:
        flat = flat[(year - 1) * 8:year * 8]
    cards = page.locator(CARDS + ':visible').evaluate_all(
        'buttons => buttons.map(b => [b.dataset.code,b.innerText])')
    assert [code for code, _ in cards] == flat, (cards, flat)
    for code, title in cards:
        name = data['courses'][code]['name']
        assert ' '.join(name.split()) in ' '.join(title.split()), (code, name, title)


def check_hard(data, state, result):
    original, courses = data['original'], data['courses']
    n, fields = state['semester'], set(state['priorities'])
    plan, allocation = result['plan'], result['allocation']
    assert result['status'] == 'optimal' and plan[:n] == original[:n]
    assert len(plan) == 6 and all(len(term) == 4 for term in plan)
    seen = set()
    for i, term in enumerate(plan):
        for j, code in enumerate(term):
            info = courses[code]
            assert code not in seen and (i+1) in info['terms'], (i, code)
            assert info['preq'] == 'NONE' or info['preq'] in seen, (i, code)
            if code in original[i]:
                assert code == original[i][j]
            choices = fields.intersection(info['direct'])
            if choices:
                assert allocation.get(code) in choices
            else:
                assert code not in allocation
        seen.update(term)
    assert len(seen) == 24 and set(allocation) <= seen
    assert 'ACCPPDE101' in plan[0] + plan[1]
    assert sum(c[-3] == '3' for c in seen) >= 6


def assert_metrics(page, data, state, result):
    """Compare rendered counts to the unique allocation, including completed work."""
    completed = set(sum(data['original'][:state['semester']], []))
    original = set(sum(data['original'], []))
    kept = original & set(sum(result['plan'], []))
    baseline = []
    for code in original:
        eligible = [f for f in data['courses'][code]['direct'] if f in state['priorities']]
        if eligible:
            baseline.append(result['allocation'].get(code, eligible[0]))
    assert int(page.locator('#kept').inner_text()) == len(kept)
    assert page.locator('[data-stat]').count() == len(state['priorities'])
    targets = {'primary': (5, 3), 'secondary': (3, 2), 'explore': (1, 1)}
    achieved = 0
    for key, preference in state['priorities'].items():
        codes = [c for c, f in result['allocation'].items() if f == key]
        advanced = sum(c[-3] == '3' for c in codes)
        expected = [len(codes), advanced, len(completed.intersection(codes))]
        row = page.locator(f'[data-stat="{key}"]')
        assert int(row.locator('.baseline').text_content()) == baseline.count(key)
        actual = row.evaluate("""r => ['.total','.advanced','.done'].map(s =>
            Number(r.querySelector(s).innerText))""")
        assert actual == expected, (key, actual, expected, state)
        n, level = targets[preference]
        met = len(codes) >= n and any(int(c[-3]) >= level for c in codes)
        achieved += met
        assert row.locator('.goal.met').count() == int(met)
        assert row.locator('.goal').text_content().strip().startswith(str(n))
        assert page.locator(f'button[data-field="{key}"][data-priority="{preference}"]').get_attribute(
            'aria-pressed') == 'true'
    assert f"{achieved} of {len(state['priorities'])}" in page.locator('#conclusion').inner_text()


def inspect(page, data, subjects, year=None):
    settle(page)
    latest = page.evaluate("""() => {
        const selected = document.querySelectorAll('button[data-field][aria-pressed=true]');
        const priorities = Object.fromEntries([...selected].map(b => [b.dataset.field,b.dataset.priority]));
        const mode = document.querySelector('[data-mode][aria-pressed=true]').dataset.mode;
        const semester = Number(document.querySelector('#semester').value);
        // A repeat visit may legitimately reuse a previously solved plan.
        const req = observed.sent.findLast(({input}) =>
            input.semester === semester && input.mode === mode &&
            Object.keys(input.priorities).length === selected.length &&
            Object.entries(priorities).every(([f,p]) => input.priorities[f] === p));
        return [req?.input, observed.received.findLast(v => v.id === req?.id)?.result];
    }""")
    state, result = latest
    assert state and result, latest
    assert set(state['priorities']) == {'PSYC', *subjects}, state
    assert int(page.locator('#semester').input_value()) == state['semester']
    assert page.locator('#announcement[aria-live=polite]').text_content().strip()
    check_hard(data, state, result)
    show_courses(page, data, result['plan'], year)
    fixed = page.locator('#grid .term.locked .course').evaluate_all(
        'cards => cards.map(c => c.dataset.code)')
    assert fixed == sum(data['original'][:state['semester']], [])
    assert_metrics(page, data, state, result)
    return state, result


def detail(page, data, card, action):
    code = card.get_attribute('data-code')
    info = data['courses'][code]
    if action == 'keyboard':
        page.keyboard.press('Enter')
    elif action == 'tap':
        card.tap()
    else:
        card.click()
    dialog = page.locator('#details')
    dialog.wait_for(state='visible')
    assert dialog.evaluate('d => d.contains(document.activeElement)')
    text = ' '.join(dialog.inner_text().split())
    assert code in text and ' '.join(info['name'].split()) in text, (code, text)
    assert ' '.join(info['why'].split()) in text
    assert ' '.join(info['description'].split()) in text
    assert re.search(r'prerequisite|requires|prior study', text, flags=re.I)
    dep = info['preq']
    if dep != 'NONE':
        assert dep in text or data['courses'][dep]['name'] in text


def historical(page, touch=False):
    """The seven-course benchmark is separate from the ordinary Psychology start."""
    assert page.locator('#demo').is_hidden()
    for control in ('#speed', '#demo'):
        getattr(page.locator(control), 'tap' if touch else 'click')()
    page.locator('#test-dialog').wait_for(state='hidden')


def desktop(page, data, options):
    show_courses(page, data, data['original'])
    geometry(page, 'desktop-start', options)
    tab_to(page, '#example')
    page.keyboard.press('Enter')
    subjects = {'ECON', 'ARIN'}
    state, result = inspect(page, data, subjects)
    assert {k:state[k] for k in ('semester','mode','priorities')} == dict(semester=2, mode='keep',
                         priorities={'PSYC': 'primary', 'ECON': 'primary', 'ARIN': 'secondary'})
    assert result['plan'] != data['original']
    geometry(page, 'desktop-example', options)
    for link in ['#why', '#guide']:
        page.locator(link).press('Enter')
        page.locator('#details').wait_for()
        assert page.locator('#content').inner_text().strip()
        geometry(page, 'desktop-' + link[1:], options)
        page.keyboard.press('Escape')
        assert page.locator(link + ':focus').count() == 1
    slider = page.locator('#semester')
    slider.focus()
    page.keyboard.press('ArrowRight')
    page.keyboard.press('ArrowRight')
    state, result = inspect(page, data, subjects)
    assert state['semester'] == 4
    geometry(page, 'desktop-four', options)

    # Momentary comparison must release even if the pointer leaves the button.
    page.locator('#hold').hover()
    page.mouse.down()
    settle(page)
    show_courses(page, data, data['original'])
    assert_metrics(page, data, state, result)
    page.mouse.move(10, 10)
    page.mouse.up()
    inspect(page, data, subjects)
    page.locator('#compare').focus()
    for active, plan in [(True, data['original']), (False, result['plan'])]:
        page.keyboard.press('Space')
        settle(page)
        assert page.locator('#compare').get_attribute('aria-pressed') == str(active).lower()
        show_courses(page, data, plan)
    page.locator('#hold').focus()
    page.keyboard.down('Enter')
    settle(page)
    show_courses(page, data, data['original'])
    page.keyboard.up('Enter')
    settle(page)
    show_courses(page, data, result['plan'])
    tab_to(page, CARDS)
    card = page.locator(CARDS + ':focus')
    code = card.get_attribute('data-code')
    detail(page, data, card, 'keyboard')
    page.keyboard.press('Escape')
    assert not page.locator('#details').is_visible()
    assert card.get_attribute('data-code') == code

    slider.fill('3')
    state, _ = inspect(page, data, subjects)
    assert state['semester'] == 3
    page.locator('#add').press('Enter')
    page.locator('#picker').wait_for()
    geometry(page, 'desktop-picker', options)
    page.locator('[data-add=DATA]').press('Enter')
    subjects.add('DATA')
    inspect(page, data, subjects)
    assert not page.locator('#add').is_visible() or page.locator('#add').is_disabled()
    for subject, priority in [('PSYC', 'explore'), ('ARIN', 'primary'), ('DATA', 'secondary')]:
        page.locator(f'[data-field={subject}][data-priority={priority}]').press('Space')
        state, _ = inspect(page, data, subjects)
        assert state['priorities'][subject] == priority
    page.locator('[data-mode=deepen]').click()
    state, _ = inspect(page, data, subjects)
    assert state['mode'] == 'deepen'
    # Final selection wins, including after a series of rapid input events.
    slider.evaluate("""s => {
        for (const n of [3,5,4,1,3,2,5,1]) {
            s.value = n;
            s.dispatchEvent(new Event('input',{bubbles:true}));
        }
    }""")
    state, result = inspect(page, data, subjects)
    assert state['semester'] == 1
    geometry(page, 'desktop-overlap', options)
    page.locator('#why').click()
    text = ' '.join(page.locator('#details').inner_text().split())
    shared = [code for code in result['allocation']
              if len(set(data['courses'][code]['direct']) & subjects) > 1]
    assert shared
    for code in shared:
        field = data['fields'][result['allocation'][code]]
        assert f"{data['courses'][code]['name']} counts towards {field}" in text
    page.keyboard.press('Escape')
    page.locator('#speed').press('Enter')
    start = page.evaluate('observed.sent.length')
    page.locator('#run-test').click()
    page.locator('#test-output table').wait_for(timeout=20000)
    assert page.evaluate('observed.sent.length') == start + 12
    assert page.locator('#test-output td').last.inner_text() == '12 of 12'
    geometry(page, 'speed-test', options)
    page.locator('#run-test').evaluate("b => { b.click(); b.closest('dialog').close(); }")
    page.wait_for_function("() => !document.querySelector('#run-test').disabled")
    assert page.evaluate('observed.sent.length') == start + 13
    assert inspect(page, data, subjects) == (state, result)

    page.emulate_media(reduced_motion='reduce')
    page.locator('#reset').click()
    historical(page)
    settle(page)
    assert slider.input_value() == '2'
    assert page.locator('[data-mode=keep][aria-pressed=true]').count() == 1
    assert page.locator('[data-remove]').count() == 0
    assert page.locator('[data-field=PSYC][aria-pressed=true]').get_attribute('data-priority') == 'primary'
    show_courses(page, data, data['original'])
    page.locator('#add').click()
    items = page.locator('#picker button[data-add]:enabled').evaluate_all('bs => bs.map(b => b.dataset.add)')
    assert sorted(items) == sorted(set(data['fields']) - {'PSYC'}) and len(items) == 24
    page.keyboard.press('Escape')
    seen = set()
    for key in items:
        add(page, key)
        _, result = inspect(page, data, [key])
        geometry(page, key)
        for code in sum(result['plan'], []):
            if code not in seen:
                detail(page, data, page.locator(f'{CARDS}[data-code="{code}"]'), 'click')
                page.keyboard.press('Escape')
                seen.add(code)
        if key == 'ECON':
            slider.fill('5')
            _, late = inspect(page, data, [key])
            assert key not in late['allocation'].values()
            assert 'Economics' in page.locator('#insight').inner_text()
            geometry(page, 'desktop-late', options)
            page.locator('#why').click()
            page.locator('#details summary').press('Enter')
            assert data['courses']['BENGATE102']['name'] in page.locator('#details').inner_text()
            geometry(page, 'desktop-timing', options)
            page.keyboard.press('Escape')
            slider.fill('2')
            inspect(page, data, [key])
        page.locator(f'[data-remove={key}]').click()
        settle(page)
        show_courses(page, data, data['original'])
    print(f'All 24 interests, {len(seen)} course details, allocations, desktop controls and comparisons passed.')


def touch(page, data, options):
    page.locator('#add').tap()
    page.locator('#picker').wait_for()
    geometry(page, 'phone-picker', options)
    page.locator('[data-add=ENVI]').tap()
    settle(page)
    add(page, 'ARIN', touch=True)
    add(page, 'ENTR', touch=True)
    interests = {'ARIN', 'ENVI', 'ENTR'}
    for year in (1, 2, 3):
        page.locator(f'[data-year="{year}"]').tap()
        state, result = inspect(page, data, interests, year=year)
    geometry(page, 'phone-three', options)
    page.locator('#compare').tap()
    settle(page)
    show_courses(page, data, data['original'], 3)
    page.locator('#compare').tap()
    inspect(page, data, interests, year=3)
    course = page.locator(CARDS + ':visible').last
    detail(page, data, course, 'tap')
    geometry(page, 'phone-course', options)
    page.keyboard.press('Escape')
    for w in (320, 768, 820, 1024, 1280, 390):
        page.set_viewport_size(dict(width=w, height=800 if w != 768 else 1024))
        page.wait_for_function("""([q,n]) => [...document.querySelectorAll(q)]
            .filter(b => b.offsetWidth).length === n""", arg=[CARDS, 8 if w <= 800 else 24])
        current = inspect(page, data, interests, year=3 if w <= 800 else None)
        assert current == (state, result), 'State lost during resize'
        geometry(page, f'resize-{w}', options)
    # Beyond-target depth only affects primary subjects.
    page.locator('[data-field=PSYC][data-priority=secondary]').tap()
    _, same_weight = inspect(page, data, interests, year=3)
    page.locator('[data-mode=deepen]').tap()
    state, deeper = inspect(page, data, interests, year=3)
    assert set(state['priorities'].values()) == {'secondary'}
    assert state['mode'] == 'deepen' and deeper == same_weight
    page.locator('#speed').tap()
    page.locator('#run-test').tap()
    page.locator('#test-output table').wait_for(timeout=20000)
    assert page.locator('#test-output td').last.inner_text() == '12 of 12'
    geometry(page, 'phone-speed', options)
    page.locator('#test-dialog .close').tap()
    page.locator('#reset').tap()
    historical(page, touch=True)
    settle(page)
    page.locator('[data-year="1"]').tap()
    show_courses(page, data, data['original'], 1)
    geometry(page, 'phone-start', options)


def enlarged(page, data, options, mode):
    page.locator('#example').click()
    settle(page)
    add(page, 'ENVI')
    if mode == 'zoom':
        # 1440 × 960 at 200% page zoom corresponds to 720 × 480 CSS px at 2 dppx.
        assert page.evaluate('innerWidth === 720 && innerHeight === 480 && devicePixelRatio === 2')
    else:
        page.evaluate("document.documentElement.style.fontSize = '200%'")
        assert page.evaluate("getComputedStyle(document.documentElement).fontSize === '32px'")
    for width in ([720] if mode == 'zoom' else [1440, 390]):
        if mode != 'zoom':
            page.set_viewport_size(dict(width=width, height=960))
        page.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
        if width <= 800:
            page.locator('[data-year="2"]').click()
        inspect(page, data, ['ECON', 'ARIN', 'ENVI'], year=2 if width <= 800 else None)
        geometry(page, f'{mode}-{width}-200', options)


def exercise(browser, url, data, options, mode):
    errors, requests = [], []
    w, h = {'phone': (390, 844), 'zoom': (720, 480)}.get(mode, (1440, 960))
    context = browser.new_context(viewport=dict(width=w, height=h), has_touch=mode == 'phone',
                                  is_mobile=mode == 'phone', device_scale_factor=2 if mode == 'zoom' else 1,
                                  reduced_motion='no-preference' if mode == 'desktop' else 'reduce')
    page = context.new_page()
    page.add_init_script('(' + WATCH + ')()')
    page.set_default_timeout(7000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    context.on('requestfailed', lambda r: errors.append((r.url, r.failure)))
    context.on('response', lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
    context.on('request', lambda r: requests.append((r.method, r.url, r.resource_type)))
    page.on('websocket', lambda s: errors.append(('unexpected socket', s.url)))
    try:
        page.goto(url, wait_until='networkidle')
        assert 'noindex' in page.locator('meta[name=robots]').get_attribute('content')
        page.wait_for_function('() => observed.received.some(r => r.ready || r.error)')
        assert page.evaluate('() => observed.received.some(r => r.ready)')
        page.locator('#welcome').wait_for()
        geometry(page,mode+'-chooser',options)
        historical(page)
        settle(page)
        fonts = page.evaluate("""async () => [...await document.fonts.ready]
            .filter(f => f.status === 'loaded').map(f => f.family)""")
        assert {'IvyMode', 'Inter'} <= set(fonts), fonts
        assert page.evaluate('() => [...document.images].every(i => i.complete && i.naturalWidth)')
        assert not errors, errors
        count = len(requests)
        if not options.axe:
            context.set_offline(True)
        if mode == 'desktop':
            desktop(page, data, options)
        elif mode == 'phone':
            touch(page, data, options)
        else:
            enlarged(page, data, options, mode)
        assert all(m == 'GET' and u.startswith(url.split('/degree-lab/')[0] + '/')
                   for m, u, _ in requests), requests
        # The optional audit probes unused font weights in the shared brand CSS.
        extra = [r for r in requests[count:] if not (options.axe and r[2] == 'font')]
        assert not extra, ('Unexpected request after loading', extra)
        assert not errors, errors
    finally:
        if errors:
            print('Page errors:', errors)
        context.close()


def failure(browser):
    """Exercise a failed download followed by a rejected solve, with real recovery."""
    release = Event()
    with local_site('solver.bin', release) as url:
        page = browser.new_page(reduced_motion='reduce')
        page.set_default_timeout(8000)
        page.goto(url, wait_until='domcontentloaded')
        page.locator('#startup[role=status]').wait_for()
        assert page.locator('#results').is_hidden()
        release.set()
        page.locator('#failure[role=alert]').wait_for()
        assert not page.locator('#results').is_visible()
        assert page.locator('#failure').inner_text().strip()
        page.locator('#retry').click()
        historical(page)
        page.locator(READY).wait_for()
        # Send one invalid term to the real worker, then restore its normal input.
        page.evaluate("""() => {
            const post = Worker.prototype.postMessage;
            Worker.prototype.postMessage = function(message, ...args) {
                Worker.prototype.postMessage = post;
                const invalid = {...message, input: {...message.input, semester: 6}};
                post.call(this, invalid, ...args);
            };
        }""")
        page.locator('#example').click()
        page.locator('#failure[role=alert]').wait_for()
        assert page.locator('#results').is_hidden()
        assert page.locator('#speed').is_disabled() and page.locator('#reset').is_disabled()
        page.locator('#retry').click()
        historical(page)
        page.locator(READY).wait_for()
        page.locator('#example').click()
        settle(page)
        assert page.locator('#failure').is_hidden()
        assert page.locator(CARDS + ':visible').count() == 24
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--screenshots', type=Path)
    parser.add_argument('--axe', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / 'degree-lab/catalog.json').read_text(encoding='utf-8'))
    with local_site() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        print(f'Chromium {browser.version}')
        for mode in ('desktop', 'phone', 'zoom', 'text'):
            exercise(browser, url, data, args, mode)
        failure(browser)
        browser.close()
    print('Touch, resize, zoom, large text, loading, assets, network isolation and retry passed.')
    if args.axe:
        print('No automated axe WCAG A/AA violations in the audited views.')


if __name__ == '__main__':
    main()
