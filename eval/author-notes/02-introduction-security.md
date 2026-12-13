Fictional author answers for benchmark sample 02 (all projects, tools, and numbers are invented for testing).

- Motivating case: in 2024 we found a cryptominer inside a Wasm module shipped with a browser extension that had about 200,000 users; the JavaScript around it looked harmless.
- wasm2c turned that 300 KB module into about 41,000 lines of C.
- wasm-decompile recovers no struct types: every field access appears as an offset from a base pointer.
- In a pilot, GPT-4o asked to decompile functions directly produced code that recompiled for only 23% of 400 functions.
- WasmLift: generated code recompiles for 92% of functions and passes differential tests for 87%.
- The 1,500 binaries come from npm packages, Chrome Web Store extensions, and the WAPM registry.
- Readability was rated by 16 security analysts in a blind comparison.
