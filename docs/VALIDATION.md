# Validation — 30 December 2026

## Executed successfully

- SHA-256 verified upstream Blood v0.0.28 Linux x86_64 archive; compiler reports Blood 0.0.28.
- Clang/LLD 19.1.7 (Debian trixie packages extracted into temporary toolchain directory; no host package changes).
- Blood package resolution and lock: 17 verified dependencies, including explicit AWS-LC TLS and UI capabilities.
- `blood check`: PASS.
- `blood lint`: PASS, zero findings.
- `blood test`: **23 native tests passed**, zero failures, zero refusals/skips.
- `blood build`: linked a native Linux x86_64 executable.
- `sh scripts/check.sh`: PASS. Tested version, real builtin HTML fixture, JSON DOM dump, tag query, and real HTTP response served over an ephemeral 127.0.0.1 socket. Redirect fixture refused with exit 1 as required.
- Native layout unit tests used the real Blood UI scene with FakeShell and validated geometry for address, sidebar and document. They also exercised the offscreen document drawing entry.
- Conformance tooling: two passing Python unit tests for nonempty snapshots, actual report evaluation, missing coverage, skip/subtest failure, and mode separation. These synthetic reports test the **gate**, not web compatibility.
- Pinned web-features archive SHA-512 and WPT archive SHA-256 verified; 815 targets and 49,039 unique mapped variants computed. All target IDs committed; no actual WPT result claims made.

## Not accepted / limitations

- Public HTTPS smoke `https://example.com/` returned a DNS resolution failure in this execution sandbox. The transport was not permitted to bypass resolver/certificate constraints. Real public HTTPS on Nexus Debian still needs validation.
- The native binary was built in a Linux environment without Wayland/XCB/xkbcommon development headers. A real GPU window or offscreen screenshot could not open. Screenshot invocation correctly refused with exit 3 instead of yielding fake pixels. The UI scene tests do not satisfy pixel or headed acceptance.
- Install upstream Linux UI development dependencies and wgpu-native v29 on the target host, build with the wrapper and perform actual screenshot/readback plus interaction/visual checks before marking headed or offscreen supported on that host.
- Initial DOM tree owns nodes and attributes, recognizes a small void/raw-text/optional-end-tag subset, and renders a semantic projection. It is not a WHATWG tokenizer/tree builder; no CSS/JS/WebIDL or standards browsing engine yet. Document limits can truncate content. History snapshots retain the bounded DOM and document model in memory, and the UI currently waits synchronously for navigation.
- Full Baseline feature count proven by actual WPT and reviewed supplemental cases in both modes: **0/815**. No WPT adapter, Test262 JS engine, or independent sandbox/security audit is currently implemented.
- The Blood compiler and TLS dependencies are pre-alpha and unaudited. Do not handle sensitive browsing or substitute the current experimental build for a secure browser.

## Acceptance status

M0 build, lint, native test, real local HTTP, headless text/DOM and layout test gates pass. Actual headed/GPU visual and public HTTPS gates remain open. The M1 owned DOM subset is in progress. No release or daily-driver readiness claim.
