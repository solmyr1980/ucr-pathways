"""Measure the shipped solver in Chromium. See benchmark.md for reproduction and scope."""
import argparse
import hashlib
import json
import math
import os
import signal
import statistics
from contextlib import contextmanager, nullcontext
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread

from playwright.sync_api import sync_playwright

from cases import cases

ROOT = Path(__file__).resolve().parents[2]
PREFIX = '/ucr-pathways/'
# Same origin and path depth as the UI. No other scripts share the worker timing run.
HARNESS = '/ucr-pathways/degree-lab/bench.html'


@contextmanager
def serve():
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == HARNESS:
                self.send_response(200)
                self.send_header('Content-Type', 'text/html')
                self.end_headers()
                self.wfile.write(b'<!doctype html><link rel="icon" href="data:,">')
            elif self.path.startswith((PREFIX + 'degree-lab/', PREFIX + 'assets/')):
                self.path = '/' + self.path.removeprefix(PREFIX)
                super().do_GET()
            else:
                self.send_error(404)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), lambda *a: Handler(*a, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f'http://127.0.0.1:{server.server_port}'
        finally:
            server.shutdown()


@contextmanager
def throttle(browser):
    """Approximate a 25% duty cycle in this test's own isolated Linux renderer.

    DevTools page CPU throttling does not slow Chromium 138 dedicated workers.
    Bind a process handle once, verify ownership, and never use a global setting.
    """
    processes = browser.new_browser_cdp_session().send('SystemInfo.getProcessInfo')['processInfo']
    renderers = [p['id'] for p in processes if p['type'] == 'renderer']
    if len(renderers) != 1 or not hasattr(os, 'pidfd_open') or not hasattr(signal, 'pidfd_send_signal'):
        raise RuntimeError('Throttling needs one dedicated Linux renderer. See benchmark.md.')
    pid = renderers[0]
    fd = os.pidfd_open(pid)
    stop = Event()

    def duty_cycle():
        while not stop.is_set():
            try:
                signal.pidfd_send_signal(fd, signal.SIGSTOP)
                stop.wait(.006)
            finally:
                signal.pidfd_send_signal(fd, signal.SIGCONT)
            stop.wait(.002)

    try:
        # Act only on a renderer descended from this Python benchmark.
        if b'--type=renderer' not in Path(f'/proc/{pid}/cmdline').read_bytes():
            raise RuntimeError('Expected a dedicated test renderer')
        ancestor = pid
        while ancestor != os.getpid():
            if ancestor <= 1:
                raise RuntimeError('Renderer does not belong to this benchmark')
            status = Path(f'/proc/{ancestor}/status').read_text()
            ancestor = int(status.split('PPid:')[1].split()[0])
        thread = Thread(target=duty_cycle, daemon=True)
        thread.start()
        try:
            yield
        finally:
            stop.set()
            thread.join()
    finally:
        os.close(fd)


START = """async () => {
    const start = performance.now();
    const worker = new Worker('./worker.js', {type:'module'});
    let number = 0;
    const receive = (id, input, invalid) => new Promise((resolve, reject) => {
        const deadline = setTimeout(() => reject(Error('Worker timeout: ' + id)), 30000);
        worker.onerror = e => reject(Error(e.message));
        worker.onmessage = ({data}) => {
            const ms = performance.now() - startTime;
            clearTimeout(deadline);
            if (invalid) {
                if (data.id !== id || !data.error || data.result) reject(Error('Expected input rejection'));
                else resolve();
            } else if (data.error || (id ? data.id !== id || data.result?.status !== 'optimal' : !data.ready)) {
                reject(Error(JSON.stringify({input, data})));
            } else {
                resolve({ms, result:data.result});
            }
        };
        const startTime = id ? performance.now() : start;
        if (id) worker.postMessage({id, input});
    });
    window.runCase = (input, invalid=false) => receive(++number, input, invalid);
    return (await receive(0)).ms;
}"""

CALIBRATE = """() => Array.from({length:7}, () => {
    let v=1;
    const t=performance.now();
    for(let i=0;i<18000000;i++) v=Math.imul(v^i,257);
    if(v!==1650917377) throw Error('Calibration failed');
    return performance.now()-t;
})"""


def phone_ids(rows):
    # Two distinct cutoffs per single and per triple, and every seventh pair.
    singles = [15*i + (i % 5) + 1 for i in range(24)]
    singles += [15*i + 5*((i // 2 % 2)+1) + (i+2) % 5 + 1 for i in range(24)]
    triples = [637 + 10*i + 2*((i+2*mode) % 5) + mode for i in range(24) for mode in range(2)]
    ids = sorted(singles + list(range(361, 637, 7)) + triples)
    if len(set(ids)) != 136 or len(rows) != 876:
        raise ValueError('Case list changed. Recheck sampling.')
    return ids


def measured(values, limit):
    ordered = sorted(values)
    return dict(n=len(values), median_ms=round(statistics.median(ordered), 2),
                p95_ms=round(ordered[math.ceil(.95 * len(values)) - 1], 2),
                max_ms=round(ordered[-1], 2), at_or_above_target=sum(t >= limit for t in values))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


def calibration(worker, slow):
    normal = statistics.median(worker.evaluate(CALIBRATE)[1:])
    if not 3 <= slow/normal <= 5.5:
        raise AssertionError(f'Check worker slowdown: {slow/normal:.2f}×')
    return dict(slow_ms=round(slow, 2), normal_ms=round(normal, 2), slowdown=round(slow/normal, 2))


def solve_all(page, browser, inputs, out, phone):
    subset = phone_ids(inputs)
    ids = subset if phone else range(1, len(inputs)+1)
    name = 'phone' if phone else 'desktop'
    requests = []
    page.on('request', lambda r: requests.append(r.url))
    with throttle(browser) if phone else nullcontext():
        init = page.evaluate(START)
        print(f'{name} ready in {init:.1f} ms', flush=True)
        initial = len(requests)
        solved = []
        for i in ids:
            item = inputs[i-1]
            response = page.evaluate('input=>runCase(input)', item)
            solved.append(dict(id=i, input=item, **response))
        save(out / (name+'.json'), solved)
        summary = measured([r['ms'] for r in solved], 2000 if phone else 500)
        summary.update(startup_ms=round(init, 2), first_ms=round(solved[0]['ms'], 2),
                       worst_input=max(solved, key=lambda x:x['ms'])['id'])
        outcomes = [(r['input'], r['result']) for r in solved]
        summary['outcomes_sha256'] = hashlib.sha256(json.dumps(outcomes, sort_keys=True).encode()).hexdigest()
        print(name, summary, flush=True)
        if not phone:
            # Exclude repeat probes from the measured distribution.
            bad = [dict(semester=0), dict(semester=6), dict(mode='other'),
                   dict(priorities={'ECON': 'primary'}),
                   dict(priorities={'PSYC': 'primary', 'UNKNOWN': 'secondary'}),
                   dict(priorities={'PSYC': 'other'}),
                   dict(priorities=dict.fromkeys(('PSYC', 'ARIN', 'DATA', 'ECON', 'MATH'), 'primary'))]
            for change in bad:
                page.evaluate('input=>runCase(input,true)', dict(inputs[0], **change))
            summary['rejected'] = len(bad)
            for i in subset:
                item = inputs[i-1]
                for order in [item['priorities'], dict(reversed(item['priorities'].items()))]:
                    response = page.evaluate('input=>runCase(input)', dict(item, priorities=order))
                    if response['result'] != solved[i-1]['result']:
                        raise AssertionError(f'Unstable solution in case {i}')
            summary['replays'] = len(subset)*2
        if len(requests) != initial:
            raise AssertionError(f'Requests after initialization: {requests[initial:]}')
        if phone:
            worker, = page.workers
            slow = statistics.median(worker.evaluate(CALIBRATE)[1:])
    if phone:
        summary.update(calibration(worker, slow))
        desktop = json.loads((out / 'desktop.json').read_text(encoding='utf-8'))
        for r in solved:
            if r['result'] != desktop[r['id']-1]['result']:
                raise AssertionError(f'Phone disagrees in case {r["id"]}')
    return summary


CHANGES = [
    '#example', 4, 5, 3, 1, '[data-mode=deepen]',
    '[data-field=ECON][data-priority=secondary]', '[data-field=ARIN][data-priority=primary]',
    '[data-field=PSYC][data-priority=explore]', '[data-mode=keep]', 2, '[data-add=DATA]',
    '[data-field=PSYC][data-priority=secondary]', 4, '[data-field=ECON][data-priority=explore]',
    '[data-mode=deepen]', 5, 3, 1, '[data-field=PSYC][data-priority=primary]',
    '[data-field=ECON][data-priority=primary]', '[data-mode=keep]', 2, 4,
    '[data-field=ARIN][data-priority=secondary]', 3, '[data-mode=deepen]', '[data-remove=DATA]',
    5, '[data-field=ECON][data-priority=secondary]',
]

CHANGE = """async action => {
    const slider = typeof action === 'number';
    const el = document.querySelector(slider ? '#semester' : action);
    const ready = () => document.querySelector('#results[aria-busy=false]');
    const frame = () => new Promise(requestAnimationFrame);
    if (!ready() || !el?.getClientRects().length || el.disabled ||
        el.matches('[aria-pressed=true]') || (slider && +el.value === action))
        throw Error('Inactive control: ' + action);
    window.lastResult = null;
    const start = performance.now();
    if (slider) {
        el.value = action;
        el.dispatchEvent(new Event('input',{bubbles:true}));
    } else el.click();
    if (ready()) throw Error('No update started: ' + action);
    do {
        await frame();
        if (!document.querySelector('#failure').hidden || performance.now()-start > 30000)
            throw Error('Update failed: ' + action);
    } while (!ready());
    await frame(); // Allow a render opportunity after the new DOM is ready.
    const ms = performance.now() - start;
    const result = window.lastResult;
    const codes = [...document.querySelectorAll('#grid .course[data-code]')].map(b => b.dataset.code);
    if (result?.status !== 'optimal' || codes.length !== 24 || new Set(codes).size !== 24 ||
        codes.join() !== result.plan.flat().join()) throw Error('Invalid plan: ' + action);
    const selected = [...document.querySelectorAll('[data-field][aria-pressed=true]')];
    const priorities = Object.fromEntries(selected.map(b => [b.dataset.field,b.dataset.priority]));
    const mode = document.querySelector('[data-mode][aria-pressed=true]').dataset.mode;
    const semester = +document.querySelector('#semester').value;
    return {action,ms,result,input:{semester,priorities,mode}};
}"""


def controls(page, browser, out, phone):
    name = 'phone' if phone else 'desktop'
    page.add_init_script("""
    // Keep a reference for validation. Leave requests and responses untouched.
    window.Worker = class extends Worker {
        constructor(...args) {
            super(...args);
            this.addEventListener('message', e => { window.lastResult = e.data.result; });
        }
    };
    new MutationObserver((changes, observer) => {
        if (document.querySelector('#workspace:not([hidden]) #results[aria-busy=false]')) {
            window.readyAt = performance.now();
            observer.disconnect();
        }
    }).observe(document, {subtree:true, attributes:true, childList:true});""")
    rows = []
    with throttle(browser) if phone else nullcontext():
        page.goto(page.url.removesuffix('bench.html'))
        # Load the historical comparison fixture via Test speed.
        page.locator('#speed').click()
        page.locator('#demo').click()
        page.wait_for_function('window.readyAt > 0')
        startup = page.evaluate('async () => {await document.fonts.ready; return window.readyAt;}')
        page.context.set_offline(True)
        for action in CHANGES:
            page.wait_for_function("""() => !document.getAnimations().some(a =>
                a.playState === 'running' && a.effect.getTiming().iterations !== Infinity)""")
            if action == '[data-add=DATA]':
                page.locator('#add').click()
            rows.append(page.evaluate(CHANGE, action))
        page.locator('#speed').click()
        page.locator('#run-test').click()
        page.locator('#run-test:enabled').wait_for()
        check = page.locator('.test-metrics td').all_text_contents()
        if len(check) != 5 or check[-1] != '12 of 12':
            raise AssertionError(f'On-device test failed: {check}')
        if phone:
            worker, = page.workers
            slow = statistics.median(worker.evaluate(CALIBRATE)[1:])
    save(out / (name+'-ui.json'), rows)
    if len(set(json.dumps(row['input'], sort_keys=True) for row in rows)) != len(rows):
        raise AssertionError('Repeated UI state')
    summary = measured([r['ms'] for r in rows], 2000 if phone else 500)
    summary.update(startup_ms=round(startup, 2), first_ms=round(rows[0]['ms'], 2), device_check=check,
                   worst_action=max(rows, key=lambda x:x['ms'])['action'])
    if phone:
        summary.update(calibration(worker, slow))
        desktop = json.loads((out / 'desktop-ui.json').read_text(encoding='utf-8'))
        for a, b in zip(rows, desktop, strict=True):
            if a['result'] != b['result'] or a['input'] != b['input']:
                raise AssertionError(f'Different UI results for {a["action"]}')
    return summary


def session(pw, origin, args, phone, ui):
    browser = pw.chromium.launch(executable_path=args.chromium)
    try:
        page = browser.new_page(viewport=dict(width=390, height=844) if phone else dict(width=1440, height=960),
                                has_touch=phone, is_mobile=phone, device_scale_factor=2 if phone else 1)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('requestfailed', lambda r: errors.append((r.url, r.failure)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('request', lambda r: errors.append(r.url) if not r.url.startswith(origin + PREFIX) else None)
        page.on('response', lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
        page.goto(origin + HARNESS)
        if ui:
            report = controls(page, browser, args.out, phone)
        else:
            report = solve_all(page, browser, cases(), args.out, phone)
        if errors:
            raise AssertionError(errors)
        return dict(chromium=browser.version, **report)
    finally:
        browser.close()


def main():
    phases = {'desktop': ['desktop'], 'phone': ['phone'], 'ui': ['ui'],
              'worker': ['desktop', 'phone'], 'all': ['desktop', 'phone', 'ui']}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--out', type=Path, required=True, help='Scratch directory outside repository')
    parser.add_argument('--phase', choices=phases, default='all')
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(ROOT):
        parser.error('Choose an output directory outside this repository')
    if args.phase == 'phone' and not (args.out / 'desktop.json').is_file():
        parser.error('Run --phase desktop first to supply expected results')
    args.out.mkdir(parents=True, exist_ok=True)
    with serve() as origin, sync_playwright() as pw:
        for phase in phases[args.phase]:
            if phase == 'ui':
                result = {k: session(pw, origin, args, k == 'phone', True) for k in ('desktop', 'phone')}
            else:
                result = session(pw, origin, args, phase == 'phone', False)
            print(phase, result, flush=True)
            result['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted((ROOT / 'degree-lab').iterdir()) if p.is_file()}
            save(args.out / (phase+'-summary.json'), result)


if __name__ == '__main__':
    main()
