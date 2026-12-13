"""Exercise the five presenter stories and check what the student sees.

Run from the root with python pilot/degree-lab/scenarios_test.py.
The independent academic tests check the source schedules separately.
"""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from ui_test import ROOT, CARDS, WATCH, geometry, local_site, settle, tab_to


def read(name):
    return json.loads((ROOT / 'degree-lab' / (name + '.json')).read_text(encoding='utf-8'))


def flatten(plan):
    return [code for term in plan for code in term]


class Visit:
    def __init__(self, browser, url, options, width, height):
        self.options = options
        self.mobile = width <= 800
        self.width = width
        self.context = browser.new_context(
            viewport=dict(width=width, height=height), has_touch=self.mobile, is_mobile=self.mobile,
            reduced_motion='no-preference' if width == 1280 else 'reduce')
        page = self.page = self.context.new_page()
        self.errors = []
        page.on('pageerror', lambda e: self.errors.append(str(e)))
        page.on('console', lambda m: self.errors.append(m.text) if m.type == 'error' else None)
        page.on('websocket', lambda s: self.errors.append(('unexpected socket', s.url)))
        self.context.on('requestfailed', lambda r: self.errors.append((r.url, r.failure)))
        self.context.on('response', lambda r: self.errors.append((r.url, r.status)) if r.status >= 400 else None)
        page.set_default_timeout(7000)
        page.add_init_script('(' + WATCH + ')()')
        page.goto(url, wait_until='networkidle')
        page.locator('#welcome').wait_for()
        if not options.axe:
            self.context.set_offline(True)
        self.catalog = read('catalog')
        self.groups_seen = set()

    def click(self, selector):
        button = self.page.locator(selector)
        if self.mobile:
            button.tap()
        else:
            button.click()

    def snap(self, stage):
        geometry(self.page, f'{self.width}-{stage}', self.options)

    def home(self):
        self.click('#reset')
        self.page.locator('#welcome').wait_for()
        assert self.page.locator('#build').is_disabled()
        assert self.page.locator('#destinations').is_hidden()
        assert not self.page.locator('#destinations').text_content().strip()
        assert self.page.locator(CARDS).count() == 0
        assert not self.errors, self.errors

    def cards(self):
        settle(self.page)
        return self.page.locator(CARDS).evaluate_all('bs => bs.map(b => b.dataset.code)')

    def complete(self, expected=None):
        """Check the rendered list against the actual 24 cards, even in original view."""
        codes = self.cards()
        assert len(set(codes)) == len(codes) == 24
        if expected is not None:
            assert codes == expected
        alumni = self.page.locator('#destinations')
        assert alumni.is_visible() and 'Where could this degree take you?' in alumni.inner_text()
        assert alumni.get_attribute('data-schedule') == ','.join(codes)
        model = self.page.evaluate("""async codes => {
            const {destinations} = await import('./destinations.js');
            return destinations(Array.from({length:6}, (_, i) => codes.slice(i*4, i*4+4)));
        }""", codes)
        programmes, employers = model['programmes'], model['employers']
        count = int(bool(programmes)) + int(bool(employers))
        self.groups_seen.add(count)
        assert alumni.locator('details').count() == count
        if not count:
            assert 'eligib' in alumni.inner_text().lower()
        for i, group in enumerate(alumni.locator('details').all()):
            is_degree = programmes and i == 0
            heading = model['heading'] if is_degree else 'Employers'
            assert heading in group.locator('summary').inner_text()
            expected_rows = programmes if is_degree else [[name] for name in employers]
            actual = group.locator('li').all_text_contents()
            assert len(actual) == len(expected_rows)
            for row, values in zip(actual, expected_rows):
                assert all(value in row for value in values)
        return codes

    def choose(self, *keys):
        for key in keys:
            self.click(f'[data-start={key}]')
        self.click('#build')
        return self.complete()

    def focus(self):
        page = self.page
        assert page.locator('[data-start]').count() == 25
        assert page.locator('#build').is_disabled()
        for key in ('#explore', '#investigate'):
            assert page.locator(key).is_enabled()
        self.snap('open')
        if self.width == 1280:
            tab_to(page, '[data-start=PSYC]')
            page.keyboard.press('Space')
            tab_to(page, '#build')
            page.keyboard.press('Enter')
            original = self.complete()
        else:
            original = self.choose('PSYC')
        assert original == flatten(read('starts')['PSYC']['plan'])
        assert 'GOSPHIL214' in original[:8]
        assert int(page.locator('[data-stat=PSYC] .total').inner_text()) == 9
        self.snap('psychology')
        self.click('#advance')
        self.complete(original)
        assert page.locator('#add').is_visible() and page.locator('#change-focus').is_visible()
        assert page.locator('#semester').input_value() == '2'
        if self.width == 1280:
            # Verify every cited encounter, including related rather than direct study,
            # against the exact completed prefix each time the slider moves.
            for elapsed in (1, 3, 4, 5, 2):
                page.locator('#semester').fill(str(elapsed))
                self.complete(original)
                self.click('#change-focus')
                labels = page.locator('[data-add]').evaluate_all('''bs => Object.fromEntries(
                    bs.map(b => [b.dataset.add, [...b.querySelectorAll('small')].map(e=>e.textContent)]))''')
                courses = [self.catalog['courses'][c] for c in original[:4*elapsed]]
                assert set(labels) == set(self.catalog['fields'])
                for key, items in labels.items():
                    direct = [c['name'] for c in courses if key in c['direct']]
                    related = [c['name'] for c in courses if key in c['support'] and key not in c['direct']]
                    expected = [prefix + ' · ' + ' · '.join(names)
                                for prefix, names in [('Direct', direct), ('Related', related)] if names]
                    assert items == expected, (elapsed, key, items, expected)
                page.keyboard.press('Escape')
                assert page.locator('#change-focus').evaluate('e => e === document.activeElement')
        self.click('#change-focus')
        available = page.locator('[data-add]:enabled').evaluate_all("bs => bs.map(b=>b.dataset.add)")
        assert sorted(available) == sorted(set(self.catalog['fields']) - {'PSYC'})
        assert 'Philosophy of Mind' in page.locator('[data-add=PHIL]').inner_text()
        self.snap('discover')
        self.click('[data-add=PHIL]')
        changed = self.complete()
        assert original[:8] == changed[:8] and changed != original
        assert page.locator('[data-stat]').count() == page.locator('[data-stat=PHIL]').count() == 1
        assert int(page.locator('#kept').inner_text()) == len(set(changed) & set(original))
        self.snap('philosophy')
        self.click('#compare')
        self.complete(original)
        self.click('#compare')
        self.complete(changed)
        self.click('#advance')
        self.complete(changed)
        assert page.locator('#semester').input_value() == '3'
        self.click('#change-focus')
        self.click('[data-add=BIOM]')
        next_plan = self.complete()
        assert next_plan[:12] == changed[:12]
        self.click('#compare')
        self.complete(changed)
        self.click('#compare')
        self.complete(next_plan)
        self.click('#back')
        self.complete(changed)
        self.click('#back')
        self.complete(original)
        self.click('#advance')
        page.locator('#semester').fill('5')
        self.complete(original)
        self.click('#change-focus')
        self.click('[data-add=COMP]')
        late = self.complete()
        assert late[:20] == original[:20]
        self.click('#why')
        self.snap('late-decision')
        page.keyboard.press('Escape')
        self.click('#advance')
        self.complete(late)
        assert page.locator('#semester').is_hidden()
        self.click('#back')
        self.complete(late)
        assert page.locator('#semester').input_value() == '5'
        self.home()

    def combine(self):
        page = self.page
        codes = self.choose('COMP', 'MEDI')
        credit = page.evaluate('observed.received.at(-1).result.allocation')
        assert set(credit) <= set(codes) and len(credit) == 14
        for key in ('COMP', 'MEDI'):
            assert list(credit.values()).count(key) == int(page.locator(f'[data-stat={key}] .total').inner_text()) == 7
        assert '10 other courses' in page.locator('#conclusion').inner_text()
        assert 'Literature' in page.locator('#insight').inner_text()
        self.snap('film-computing')
        self.click('#why')
        self.snap('complements')
        page.keyboard.press('Escape')
        self.home()

    def explore(self):
        page = self.page
        openings = read('explore')
        self.click('#explore')
        if self.width == 1280:
            seen = set()
            for item in openings:
                codes = self.cards()
                assert codes == item['plan'][0]
                seen.add(tuple(codes))
                assert page.locator('#destinations').is_hidden()
                self.click('#another')
            assert len(seen) == len(openings)
        terms = openings[0]['plan']
        assert self.cards() == terms[0] == ['ACCPPDE101', 'DISDATA111', 'HCBGATE102', 'MCCCOMM111']
        assert page.locator('#destinations').is_hidden()
        self.snap('explore')
        self.click('[data-code=DISDATA111]')
        assert 'Introduction to Data Science' in page.locator('#details').inner_text()
        page.keyboard.press('Escape')
        self.click('.timing-tip summary')
        assert openings[0]['loss'][0]['ECON'] in page.locator('.timing-tip').inner_text()
        self.click('#adopt')
        assert page.locator('#pursue').is_disabled()
        for k in ('PSYC', 'DATA', 'COMM'):
            assert page.locator(f'[data-pick={k}]').is_visible()
        self.click('[data-pick=PSYC]')
        self.snap('choose-psychology')
        self.click('#pursue')
        focus = self.complete()
        assert focus[:4] == terms[0] and int(page.locator('[data-stat=PSYC] .total').inner_text()) == 9
        self.click('#advance')
        self.complete(focus)
        self.click('#change-focus')
        self.click('[data-add=ECON]')
        assert self.complete()[:8] == focus[:8]
        self.home()
        self.click('#explore')
        self.click('#adopt')
        self.click('#continue-exploring')
        assert self.cards() == flatten(terms)
        assert page.locator('#destinations').is_hidden()
        self.snap('explore-year')
        self.click('[data-pick=DATA]')
        self.click('#other')
        self.click('[data-add=MEDI]')
        self.click('#pursue')
        codes = self.complete()
        assert codes[:8] == flatten(terms)
        assert page.locator('[data-stat]').count() == 2
        self.snap('pursue-two')
        self.home()

    def investigate(self):
        page, source = self.page, read('zeeland')
        plans = source['plans']
        default = flatten(plans[127]['terms'])
        self.click('#investigate')
        assert self.cards() == [] and page.locator('#destinations').is_hidden()
        self.snap('question')

        def positions():
            return page.locator('#grid .term > :not(.when)').evaluate_all('''cards => cards.map(c => {
                const b = c.getBoundingClientRect();
                return [Math.round(b.left + scrollX), Math.round(b.top + scrollY), Math.round(b.bottom + scrollY)];
            })''')

        if self.width == 1280:
            projection = positions()
            assert len(projection) == 24 and projection[-1][-1] <= 720
        steps = {g['key']: g['step'] for g in source['groups']}
        steps['core'] = 6
        for step in range(1, 7):
            if self.width == 1280:
                page.locator('#next-reveal').press('Enter')
            else:
                self.click('#next-reveal')
            expected = [c for c in default if steps[source['courses'][c]['group']] <= step]
            assert self.cards() == expected
            assert source['question'] in page.locator('main').inner_text()
            assert source['steps'][step - 1] in page.locator('#story-summary').inner_text()
            assert page.locator('#destinations').is_visible() == (step == 6)
            legend = page.locator('#story-controls .perspective')
            labels = [g['label'] for g in source['groups'] if g['step'] <= step]
            assert legend.count() == len(labels)
            for label, item in zip(labels, legend.all()):
                assert label in item.inner_text()
            # Check semester and slot for every reveal, including holes.
            slots = page.locator('#grid .term').evaluate_all("""terms => terms.flatMap(term =>
                [...term.children].filter(c => !c.matches('.when')).map(c => c.dataset.code || null))""")
            assert slots == [code if code in expected else None for code in default], slots
            if self.width == 1280:
                assert positions() == projection, 'Projector grid moved during a reveal'
            if step == 2 and not self.mobile:
                # The prerequisite belongs to a later reveal, but it is already
                # scheduled in the curated degree. Keep that timing in details.
                assert 'BENGATE102' not in expected
                self.click('[data-code=BENECON314]')
                text = page.locator('#details').inner_text()
                assert 'BENGATE102' in text and 'semester 2' in text.lower() and 'undefined' not in text
                page.keyboard.press('Escape')
            if step in (1, 5, 6):
                self.snap(f'question-{step}')
        self.complete(default)
        if self.width == 1280:
            page.emulate_media(forced_colors='active')
            # Axe mixes the authored text colour with Chromium's overridden
            # background under forced colours. Compare actual rasterised pixels
            # here. The preceding full-degree view gets the normal axe audit.
            geometry(page, '1280-question-forced-colours',
                     argparse.Namespace(screenshots=self.options.screenshots, axe=None))
            assert page.locator('#grid .course .key:visible').count() == 23
            image = page.locator('#story-controls h2').screenshot()
            black, white = page.evaluate('''async bytes => {
                const b = await createImageBitmap(new Blob([Uint8Array.from(bytes)], {type:'image/png'}));
                const c = new OffscreenCanvas(b.width, b.height).getContext('2d');
                c.drawImage(b, 0, 0);
                const rgba = c.getImageData(0, 0, b.width, b.height).data;
                let dark=0, light=0;
                for(let i=0; i<rgba.length; i+=4) {
                    const rgb = rgba[i]+rgba[i+1]+rgba[i+2];
                    if (rgb<90) dark++;
                    if (rgb>675) light++;
                }
                return [dark,light];
            }''', list(image))
            assert black > 50 and white > 50, (black, white)
            page.emulate_media(forced_colors='none')
        self.click('#replay')
        assert self.cards() == [] and page.locator('#destinations').is_hidden()
        self.click('#show-all')
        self.complete(default)
        assert not page.locator('#story-controls .latest').count()
        assert 'Eight perspectives' in page.locator('#story-summary').inner_text()
        # Each legend button should open exactly the courses for one discipline,
        # including disciplines revealed together in the guided sequence.
        for i, group in enumerate(source['groups']):
            button = f'[data-review="{i}"]'
            self.click(button)
            roster = [c for c in default if source['courses'][c]['group'] == group['key']]
            assert page.locator('#detail-title').text_content() == group['label']
            assert page.locator('#content h3').all_text_contents() == [
                self.catalog['courses'][c]['name'] for c in roster]
            paragraphs = page.locator('#content p').all_text_contents()
            assert paragraphs == [group['why']] + [source['courses'][c]['role'] + ' · ' +
                                                 source['courses'][c]['why'] for c in roster]
            if i == 0:
                self.snap('review-foundations')
            page.keyboard.press('Escape')
            assert page.locator(button).evaluate('e => e === document.activeElement')
        self.click('#customize')
        self.snap('perspectives')
        assert page.locator('[data-bit]:enabled').count() == 7
        mutually_independent = (8, 16, 32, 64)
        for bit in mutually_independent:
            self.click(f'[data-bit="{bit}"]')
            self.click('#generate')
            expected = flatten(plans[127 ^ bit]['terms'])
            self.complete(expected)
            assert set(expected) != set(default)
            self.click(f'[data-bit="{bit}"]')
        for bit in (1, 2, 4, 8, 16, 32, 64):
            self.click(f'[data-bit="{bit}"]')
        self.click('#generate')
        self.complete(expected)
        assert plans[0]['reason'] in page.locator('#workspace').inner_text()
        self.snap('infeasible')
        fix = page.locator('[data-fix]').first
        mask = int(fix.get_attribute('data-fix'))
        assert mask in plans[0]['fixes']
        self.click(f'[data-fix="{mask}"]')
        self.complete(flatten(plans[mask]['terms']))
        self.click('#restore')
        self.complete(default)
        if self.width == 1440:
            self.subsets(plans, default)
        self.home()

    def subsets(self, plans, prior):
        """Check every submission with the actual controls, changing one selection at a time."""
        page = self.page
        if not page.locator('#generate').is_visible():
            self.click('#customize')
        mask = 127
        for n in range(1, 129):
            i = n % 128
            new = 127 ^ i ^ (i >> 1)  # cycle through all bitsets in Gray code order
            self.click(f'[data-bit="{mask ^ new}"]')
            self.click('#generate')
            mask = new
            case = plans[mask]
            if 'terms' in case:
                prior = flatten(case['terms'])
                assert not page.locator('[data-fix]').count()
            else:
                assert case['reason'] in page.locator('#workspace').inner_text()
                assert 'Last valid degree' in page.locator('#story-summary').inner_text()
                fixes = page.locator('[data-fix]').evaluate_all('bs => bs.map(b => +b.dataset.fix)')
                assert fixes == case['fixes'], (mask, fixes, case['fixes'])
            assert self.cards() == prior, mask
            assert page.locator('#destinations').get_attribute('data-schedule') == ','.join(prior)
            if mask == 125:
                assert read('zeeland')['overlap'] in page.locator('#story-summary').inner_text()
                self.click('[data-code=BENGATE102]')
                assert read('zeeland')['overlap'] in page.locator('#details').inner_text()
                page.keyboard.press('Escape')

    def destinations(self):
        for keys in [('ENTR',), ('ECON', 'DATA'), ('BIOM',), ('LAWJ',)]:
            self.choose(*keys)
            if keys == ('ECON', 'DATA'):
                assert self.page.locator('#programmes li').count() == 2
                assert not self.page.locator('#employers').count()
            if keys == ('LAWJ',):
                assert 'Postgraduate programmes' in self.page.locator('#programmes summary').inner_text()
            for summary in self.page.locator('#destinations summary').all():
                summary.press('Enter')
                assert summary.locator('..').locator('li').first.is_visible()
            self.snap('destinations-' + '-'.join(keys))
            self.home()
        assert self.groups_seen == {0, 1, 2}, self.groups_seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--screenshots', type=Path)
    parser.add_argument('--axe', type=Path)
    options = parser.parse_args()
    if options.screenshots:
        options.screenshots.mkdir(parents=True, exist_ok=True)
    with local_site() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=options.chromium)
        for width, height in [(1280, 720), (390, 844), (320, 640), (1440, 900)]:
            visit = Visit(browser, url, options, width, height)
            try:
                for scenario in ('focus', 'combine', 'explore', 'investigate', 'destinations'):
                    getattr(visit, scenario)()
                    print(width, scenario, 'passed', flush=True)
            finally:
                visit.context.close()
        browser.close()


if __name__ == '__main__':
    main()
