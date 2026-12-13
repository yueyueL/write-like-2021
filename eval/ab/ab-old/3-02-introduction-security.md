WebAssembly (Wasm) was designed so that browsers could run computationally intensive code at near-native speed, and it now powers games, video editors, blockchain smart contracts, and serverless functions. Every major browser supports Wasm, and standalone runtimes such as Wasmtime and WasmEdge run it outside the browser.

Wasm modules are shipped as compact binaries, which makes them hard to inspect, and attackers have noticed. Wasm binaries increasingly conceal cryptojacking scripts, obfuscated malware loaders, and vulnerable third-party modules from traditional JavaScript-focused analysis tools.

Security analysts need to understand what a Wasm module actually does. Decompilers lift low-level bytecode back to readable source code, so analysts can reason about program behavior, audit third-party dependencies, and detect malicious logic. However, the output of existing Wasm decompilers, such as wasm2c and wasm-decompile from the WebAssembly Binary Toolkit, is verbose and poorly typed, and it often cannot be recompiled. That output has no meaningful variable names, represents data structures as raw memory offsets, and hides control flow behind low-level artifacts.

Large language models (LLMs) have performed strongly on code understanding and generation, so they might be able to turn raw bytecode into human-readable source code. But LLMs hallucinate, struggle with long binaries, and cannot guarantee correctness because they lack precise semantics.

We present WasmLift, a hybrid approach to Wasm decompilation that pairs static analysis with an LLM. An LLM can produce the readable structure that static tools cannot, but it tends to get facts such as types and memory layouts wrong. Static analysis can recover those facts. We make three contributions:

- A pipeline that grounds LLM generation in type and memory-layout facts recovered by static analysis.
- An iterative repair loop that revises the generated code until it compiles and passes differential tests.
- An evaluation on 1,500 real-world Wasm binaries, in which WasmLift improves readability and correctness over existing tools.
