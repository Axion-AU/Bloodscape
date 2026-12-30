# Bloodscape Navigator engineering contract

Goal: a complete Blood-native Chrome replacement, headed and headless, with full locked Baseline support. Follow the pinned Blood skill/API docs at https://github.com/anomalyco/blood/tree/v0.0.28/skills/blood. Check official signatures with the compiler, not invented Rust-like syntax.

- Runtime language Blood. No Chromium/Gecko/WebKit/Electron, WebView, delegation to installed browsers or substitution of another browser in conformance. Explicit, narrow platform/native primitive dependencies are permitted.
- The **same** engine, security model and rendering pipeline in headed and headless. Test both and preserve truthful status.
- Review docs/ROADMAP.md, conformance/target.json and conformance/README.md before feature work.
- Do not expand authority granted to remote documents without an explicit security design and isolation tests. Do not bypass TLS or origins.
- Build with the pinned toolchain. Run blood check, blood lint, blood test, and blood build for runnable changes. Invoke real headless fixtures, real socket tests, and GPU/headed visual testing when relevant. Verify failure paths, not just success.
- New engine work must be backed by executable tests, mapped WPT/Test262 coverage as applicable, a documented implementation subset and non-regression. Never claim a feature supported on stub/partial evidence; missing test cases and skipped tests are failures for release.
- Reuse first-party packages for primitives; native library boundaries must be documented and reviewed. No paid services or automatic spend assumed.
- Avoid wholesale rewrites of the navigation shell during standards work. Put code in a clean layer, define contracts, and evolve the shared DOM tree builder into the actual WHATWG tokenizer and insertion modes as M1 progresses.
- Baseline target advances only by versioned, reviewable snapshot changes. Distribution safety and daily-driver readiness are additional gates.
