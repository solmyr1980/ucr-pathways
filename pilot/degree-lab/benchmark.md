# Browser performance and repeatability

## Open starting subjects · 12 December 2026

The [new starting-plan checks](starting-plans.md#verification-on-12-december-2026) cover 778 calculations. Repeating the original 876 desktop calculations produced the same digest, a median of 11.6 ms and a maximum of 104.8 ms. The optional psychology example also passed all 30 interface changes in each profile. The median and maximum times were 47.2 and 124.1 ms on desktop and 124.0 and 292.5 ms at 3.56× measured CPU slowdown. All 60 results matched the offline objectives. These comparisons exclude time spent selecting starting subjects. The two tables below preserve the original benchmark for comparison.

## Original psychology experiment · 12 December 2026

All 876 desktop calculations finished in under 500 ms. All 136 calculations in the throttled browser finished in under 2,000 ms. These measurements cover one Linux test machine. Performance on a physical phone remains an open question.

| Chromium session | Calculations | Worker setup | Median | 95th percentile | Maximum | At or above target |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Desktop | 876 | 134.0 ms | 12.4 ms | 23.1 ms | 154.9 ms | 0 |
| Phone viewport with CPU throttling | 136 | 228.2 ms | 57.6 ms | 117.7 ms | 533.1 ms | 0 |

The first calculation was the slowest in each session. The remaining requests took at most 71.5 ms on desktop and 275.0 ms with throttling. On desktop the median fell from 16.5 ms after one completed semester to 2.0 ms after five. Later decisions leave fewer courses for the solver to place.

## What the tests measure

The [benchmark](benchmark.py) serves the site's actual assets on loopback under the GitHub Pages path. Each session starts a fresh headless browser. Setup runs from worker creation to the ready message and includes local resource loading, decompression, WebAssembly compilation and initialization. The compressed solver alone is 1,354,625 bytes. Public network latency and transfer rates will affect the initial wait.

Each calculation starts immediately before the page posts one request and ends when it receives the worker's reply. This includes messaging, model construction, optimization and the engine's checks. The browser clocks elapsed time with `performance.now()`. Requests run sequentially with the same worker throughout a session. The first request counts. Each distribution uses the ordinary median and nearest-rank 95th percentile. A timeout, browser error, unexpected request after setup or missing optimum fails the worker test.

The [876 cases](cases.py) cover all 24 additional fields at each priority and decision point individually, all 276 pairs once and 24 selected triples at all five decision points in both modes. Each mode accounts for 438 requests. The throttled sample uses 48 single-interest requests, 40 pairs and 48 triples. It includes every field, decision point and priority with 68 requests in each mode. The selection is deterministic. Most triples and priority combinations remain untested.

The [offline checker](reference.py) confirmed all six objectives and the progression tie-break for every calculation in both sessions. It checks academic feasibility separately from timing. All 136 throttled replies matched their desktop counterparts exactly, including course order and allocation. Seven malformed requests returned errors. The same worker then reproduced all 136 selected plans twice, once in the original field order and once with the field order reversed. These probes are outside the timing distributions.

## From a control change to a rendered result

| Chromium session | Changes | Initial page ready | Median | 95th percentile | Maximum | At or above target |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Desktop | 30 | 202.2 ms | 52.2 ms | 89.3 ms | 126.8 ms | 0 |
| Phone viewport with CPU throttling | 30 | 582.7 ms | 126.15 ms | 370.2 ms | 494.4 ms | 0 |

The interface test opens the actual page in a fresh browser, waits for the initial plan and fonts, then puts the browser context offline. It runs the Economics and AI example, visits every semester setting, changes priorities and strategy, adds data science and removes it. Each of the 30 changes produces a different set of inputs. The test compares the 24 displayed course codes in order with the worker's reply, including the years hidden in the phone layout.

Initial page time starts at navigation and ends when the original plan is ready. It includes local loading, worker setup and first calculation. For each later change, timing starts at programmatic button or slider input. It includes calculation, layout and one rendering opportunity after the new results are ready. The script waits for animations to finish between changes, outside that interval. The figures exclude time spent locating a control, physical touch latency and the end of the card animation.

Selecting Keep courses took longest on desktop. The initial Economics and AI example took longest with throttling. Both produced identical schedules and allocations across all 30 changes, representing 24 distinct course and semester assignments. All 60 results matched the offline objectives and passed the workbook checks.

For a comparable check on a physical device, open **Test speed** and select **Run test**. Keep the tab active. The page calculates [12 examples](../../degree-lab/device.json) offline with the loaded worker and compares six scores for each plan against [independently generated values](device.py). It displays local timings and counts. Results stay on the device. Both browser sessions matched all 12 sets of scores, with maximum times of 39.3 ms and 137.8 ms respectively. The check measures calculation time after loading and excludes interface rendering.

## Interpreting the phone test

The desktop viewport measures 1,440 × 960 CSS pixels. The phone viewport measures 390 × 844 CSS pixels with touch emulation and a pixel ratio of two. In this Chromium build the usual DevTools page slowdown left the dedicated worker running at full speed. Instead the script identifies the single renderer in its own freshly launched browser, verifies its ancestry and uses a Linux process handle to pause it for about six milliseconds out of every eight. This also slows its worker. No system settings change.

After timing, the script runs a fixed integer loop in that same worker with and without throttling. It discards the first pass of each set and compares the medians of the next six. The worker test measured 82.9 ms against 20.4 ms, a 4.06× slowdown. The interface test measured 82.0 ms against 20.3 ms, a 4.04× slowdown. This models reduced CPU availability. A real device can differ in processor architecture, memory, browser, thermal limits and network speed.

## Reproduce the checks

This run used Python 3.12.16, Playwright 1.62.0, Chromium 138.0.7204.0 from `@sparticuz/chromium@138.0.2`, NumPy 2.3.5, SciPy 1.17.0 and openpyxl 3.1.5 on Linux x86-64 on an AMD EPYC 9V74 host. Use a fresh Python environment from the repository root. The following commands use the Chromium version supplied by Playwright. To select a separate Chromium executable, add `--chromium /path/to/chromium` to the benchmark command.

```sh
python -m pip install playwright==1.62.0 numpy==2.3.5 scipy==1.17.0 openpyxl==3.1.5
python -m playwright install chromium
out="$(mktemp -d)"
python pilot/degree-lab/benchmark.py --out "$out"
python pilot/degree-lab/reference.py "$out/desktop.json"
python pilot/degree-lab/reference.py "$out/phone.json" --subset
python pilot/degree-lab/reference.py "$out/desktop-ui.json" --subset
python pilot/degree-lab/reference.py "$out/phone-ui.json" --subset
```

The throttled phases need Linux with process handles and a single dedicated renderer. Use `--phase desktop` for the desktop worker alone on other systems. On Linux, `--phase worker` runs both worker sessions and `--phase ui` runs both interface sessions. The output directory holds each request, result and elapsed time, plus summaries with browser versions, calibration values and file hashes. The desktop input and result pairs, excluding timing, had SHA-256 `eb13eb7f8afe4b659f9d8ea7e231e93aa7943b131d30db31d32db7d40ad8c484`. Timing varies with the host and current load.
