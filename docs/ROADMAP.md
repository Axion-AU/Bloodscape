# Bloodscape Navigator — Chrome replacement programme

## Product acceptance

An actual new browser engine, in Blood. No embedding or driving another browser to satisfy a browser-engine acceptance test. Platform libraries (GPU, windowing, fonts, TLS, codecs and OS sandbox primitives) are permitted behind narrow capability boundaries; they are not browser engines. A Python test harness and the upstream WPT/test262 tools are development tools, not application runtime dependencies.

The native user-facing application and headless service must consume the same engine and process isolation architecture. Linux x86-64 (Nexus Debian) is the first verified deployment target, with Windows and macOS after the common core is stable. Mobile and cross-platform packaging are separate delivery tracks; do not confuse them with Baseline feature status.

The full target is the 815 Baseline high/low IDs in web-features 3.51.0, locked to a reproducible hash, plus a rolling catalogue update process. This target is intentionally stronger than selecting only Widely Available. Baseline describes cross-browser interoperability; it is not a certification of Bloodscape, a security audit, or a complete enumeration of Chrome product features.

## Architecture

```
browser process / authority broker (Blood)
  ├─ native shell (headed)
  ├─ headless API / automation server
  ├─ profile, tab, navigation, process lifecycle
  ├─ network process → DNS, HTTP/1.1, H2/H3, TLS, cache, cookies
  ├─ sandboxed renderer processes
  │     ├─ byte stream → encoding → HTML tokenizer → HTML tree builder → DOM
  │     ├─ CSS tokenizer → parser → CSSOM → selector matching → cascade
  │     ├─ computed values → layout → display list → raster/composite
  │     ├─ ECMAScript parser → bytecode VM → heap/GC → job queue
  │     ├─ WebIDL binding layer → DOM/events/web APIs
  │     └─ accessibility and selection trees
  ├─ GPU / media / image services
  └─ storage and permissions brokers
```

Keep deterministic pure kernels independent of host effects. All IO enters via typed service capabilities. Renderer-side web content must never obtain arbitrary filesystem, process, credential, or native OS authority. Blood's current type checker is not, on its own, a security boundary. Host IPC and OS sandboxes are mandatory before arbitrary scripts, media, and untrusted documents are treated as safe.

The current semantic document is a bootstrap surface, not the final architecture. An owned bounded DOM arena now feeds the reader; replace its incomplete tokenizer/tree construction with the standards algorithm while preserving the common tree projection. Keep the public page model and navigation responsibilities separate from layout and scripting. Do not evolve the initial reader parser into an undocumented second parser. Both headed and headless must use the new engine as each subsystem lands.

## Commissioning gates (dependency order, parallel work only where independent)

| Milestone | Deliverable | Acceptance gate |
| --- | --- | --- |
| M0: bootstrap | Pinned toolchain, build, native shell, text headless, loopback fixture, offscreen path, conformance target | Native tests + build + real HTTP fixture; no Baseline claims; actual headed and GPU capture on Nexus pending |
| M1: document foundation | WHATWG encodings, streaming tokenizer, insertion modes, DOM arena and live mutation, namespaces, malformed-input recovery, URL Standard | html5lib tokenizer/tree construction corpus and relevant WPT DOM/HTML sets; deterministic DOM serialization; no traps under bounded fuzz |
| M2: CSS and paint | CSS syntax/OM, selectors, cascade, inheritance, computed values, fonts, text shaping, writing modes, block/inline layout, replaced elements, clipping, stacking | Reftests for simple documents; fixed fonts/viewport; real screenshot diffs; style and layout invalidation tests |
| M3: modern layout | Flexbox, Grid, tables, floats, positioning, overflow/scroll, media/container queries, sizing/containment, transforms, transitions and animation | Mapped WPT layout/reftest sets; resize, scroll, input and DPR parity |
| M4: JS engine | ECMAScript lexer/parser, lexical environments, objects, prototypes, functions, arrays, values, bytecode interpreter, GC, exceptions, modules, promises, jobs, BigInt, RegExp, typed arrays, Intl | Pinned official Test262. Test feature flags, strict/non-strict, negative parse/runtime cases, async jobs and GC. No using another JS engine as the proof |
| M5: DOM + scripting | WebIDL bindings, events, timers, microtask checkpoints, script scheduling, selectors, custom elements, Shadow DOM, forms, mutation/intersection/resize observers | Cross-engine WPT harness/subtests, event ordering, navigation lifecycle, DOM/JS integration and reentrancy tests |
| M6: network & storage | Fetch, streaming body, CORS, HTTP cache, cookies/SameSite, origin/partition boundaries, local/session storage, IndexedDB, workers and service workers, WebSocket, offline | Multi-origin/secure-context WPT server, policy and storage isolation tests; adversarial redirects, framing and credentials checks |
| M7: graphics/audio/device | Canvas, SVG, image formats, WebGL, WebGPU, audio/video and media APIs, clipboard, device/permission interfaces, accessibility | Mapped reftests and API tests on declared hardware; permission denials and fallbacks; conformance coverage reviewed for all applicable feature IDs |
| M8: standards runner | WebDriver Classic and/or BiDi with pinned WPT integration; full Test262 + WPT manifests, reftest screenshots, testdriver actions, multi-origin harness | Every mapped test variant can be scheduled; captures actual Bloodscape version/commit; no skipping unsupported tests or substituting different products |
| M9: Baseline | Remaining interoperable features and compatibility gaps | 815/815 locked features independently reviewed and passing all required cases in both headed and headless reports. Regressions block promotion. New catalogue version creates new target, not silent scope change |
| M10: daily-driver parity | Site isolation, robust sandbox, password/credential handling, downloads/permissions, history/profile management, updates, crash recovery, keyboard/a11y, devtools, extensions, automation, import, codecs, OS integration, internationalization | Security review, performance/resource budgets, representative sites/workflows, hostile-input fuzz/ASAN where applicable, user acceptance. Chrome replacement is not declared at M9 alone |

Do not wait until M8 to start a test runner: add it as soon as the document/JS engine is capable, and expand throughout M1–M7. M8 is completion of the automation surface. Device-specific tests need declared supported environments, not false positive emulation. Unavailable hardware is a blocker, not a passing case.

## Performance and product priority

Start with correctness and deterministic execution. Instrument parse, style, layout, JS execute, paint, composite, per-tab RSS, startup, crash and input latency; benchmark against pinned browser versions using the same fixtures and cold/warm conditions. User-facing replacement criteria include browser memory, idle CPU, startup and agent throughput, not only DOM feature count. Resource ceilings must reject or cancel gracefully, not hang Nexus Debian.

No paid APIs, telemetry, cloud sync, extension storefront or automatic expenditure are assumed in implementation. Use free upstream standards corpora and local test infrastructure. Never disable certificate verification to unblock a test.

## Stage promotion

Every milestone needs a real artifact, a reproducible command, recorded versions, measured scope, tests and an honest limitations section. A compiler pass is not a renderer pass, a shell screenshot is not a WPT pass, and a WPT pass is not a sandbox audit. Fix blockers and regressions before promotion; no “done” stories based on stubs. The locked Baseline target is a release gate rather than a percentage score derived from implemented function names.
