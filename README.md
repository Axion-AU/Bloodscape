# Bloodscape Navigator

An independent, Blood-native browser and engine. The product is Bloodscape Navigator; the engine, GitHub repository, package and executable remain Bloodscape / `bloodscape`. **The goal is to replace Chrome, not wrap it.**

Bloodscape will run the same engine as a native desktop application and as a headless browser for people, CI and AI agents. The release target is every widely available and newly available Web Platform Baseline feature in the pinned catalogue, followed by continuous tracking of new features.

**Status: engine construction, milestone 0 with the first M1 DOM slice.** The initial executable is a static HTML/DOM semantic browser, not a modern-web-compatible browser yet. No Baseline coverage is claimed. Do not use this build for credentials, payments, private browsing, or sensitive information.

## Build

Bloodscape targets [Anomaly Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28). The compiler is early pre-alpha; its TLS and crypto components are unaudited. The source runtime is Blood. The only foreign code at this milestone comes from upstream Blood's native UI and TLS platform adapters; no Chromium, WebKit, Gecko, WebView, Electron or browser subprocess is used.

On Debian 13 / Ubuntu, install Clang 19 or newer, LLD, Git and the native UI dependencies before building the headed/offscreen executable. The upstream [UI guide](https://github.com/anomalyco/blood/blob/v0.0.28/pkg/ui/README.md) lists platform requirements.

```sh
sudo apt install clang-19 lld-19 libwayland-dev libxcb1-dev libxcb-randr0-dev \
  libxkbcommon-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev mesa-vulkan-drivers
# Install Blood 0.0.28 and wgpu-native 29 as described in the pinned upstream docs.
export PATH="$HOME/.blood/bin:$PATH"
blood --version
blood pkg lock
blood check
blood lint
blood test
mkdir -p build
blood build -o build/bloodscape
```

For wgpu-native unpacked into a custom prefix, set `WGPU_PREFIX` and use the checked-in Clang wrapper. The wrapper explicitly requires the GPU headers and keeps the dynamic loader path. Do not use it if the platform is not Linux.

```sh
export WGPU_PREFIX="$HOME/.local/wgpu-native"
export BLOOD_CC="$PWD/scripts/wgpu-clang"
blood build -o build/bloodscape
```

### Run

```sh
# Native desktop shell (sidebar tabs, address/search, navigation, session bookmarks).
./build/bloodscape

# No display required for text inspection.
./build/bloodscape --headless bloodscape:fixture
./build/bloodscape --headless https://example.com/
./build/bloodscape --dump-dom bloodscape:fixture
./build/bloodscape --query-tag a bloodscape:fixture

# Windowless 960x720 viewport PNG through the same document drawing path.
# Needs the installed native GPU backend; exits nonzero without it.
./build/bloodscape --screenshot fixture.png bloodscape:fixture

# Explicit development fixture mode: single HTTP request to literal loopback.
# It never follows redirects and does not enable broader private-network browsing.
./build/bloodscape --headless-local http://127.0.0.1:8000/
./build/bloodscape --dump-dom-local http://127.0.0.1:8000/
./build/bloodscape --screenshot-local fixture.png http://127.0.0.1:8000/
```

Headless text mode returns 0 on a rendered response, 1 on a refused/failed navigation, 2 on invalid invocation. Screenshot mode also returns 3 when offscreen rendering fails/unavailable and 4 on encoding or output failure. It does not manufacture an image as a fallback.

### Current capabilities and boundaries

- Native UI design with a vertical tab workspace, address/search, back/forward/reload, new/close/switch tabs and session bookmarks. Shell and layout tests are not a GPU visual acceptance test.
- Single owned DOM arena with stable node IDs, parent/child relationships, attributes, comments, doctypes and decoded text; JSON DOM dump and tag query output. Tree construction implements an explicitly partial HTML subset, not WHATWG insertion modes. The native renderer projects this exact tree.
- Bounded HTML semantic parsing: title, text, headings, paragraphs, lists, links, basic preformatted blocks and image alternative text, with entity interpretation. No script execution or subresource downloads.
- Public HTTPS transport with system certificate verification and explicit Blood AWS-LC provider, response caps, timeouts, limited redirects and private-address/HTTPS-downgrade refusals. Plain HTTP is restricted to the explicit loopback-only fixture mode.
- Text headless commands and native-GPU offscreen capture share the same page model. The two modes must eventually share the complete standards engine.
- No CSS layout engine, JavaScript VM, event loop, Web APIs, origin isolation, full browser storage, WebDriver, extension runtime, site compatibility or production security certification yet.
- Network navigation currently blocks the UI until it returns. Timeout limits apply to each request hop. Session history/bookmarks are bounded and in-memory only.

## Conformance, not demos

The [locked Baseline target](conformance/target.json) is generated from web-features **3.51.0** and a matching pinned WPT feature manifest.

| Target | Count |
| --- | ---: |
| Widely available | 664 |
| Newly available | 151 |
| Total | **815** |
| Features with WPT mappings | 602 |
| Features with mapping gaps | 213 |
| Distinct mapped WPT variants | 49,039 |
| Features verified end-to-end by Bloodscape today | **0** |

No release may claim full Baseline until every target feature passes the reviewed mapped and supplemental tests in both modes. See [conformance](conformance/README.md) and [the engine roadmap](docs/ROADMAP.md).

## Verification

```sh
sh scripts/check.sh
python3 -m unittest discover -s conformance -v
sh conformance/fetch-sources.sh
```

The check script performs engine tests, lint, native build, built-in headless fixture execution and a real loopback HTTP smoke. Offscreen screenshot checking is opt-in until the GPU backend has been installed. See [validation notes](docs/VALIDATION.md) for what has and has not been verified.

## License

MIT. See LICENSE. Third-party libraries retain their own licenses.
