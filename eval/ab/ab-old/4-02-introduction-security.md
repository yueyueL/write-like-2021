WebAssembly (Wasm) was originally designed so that browsers could run compute-intensive code at near-native speed, and it is now used in video editors, games, serverless functions, and blockchain smart contracts. Every major browser supports it, and standalone runtimes such as Wasmtime and WasmEdge run it outside the browser.

Wasm modules ship as compact binaries, which makes them hard to inspect. Cryptojacking scripts, obfuscated malware loaders, and vulnerable third-party modules increasingly hide inside Wasm binaries, where traditional analysis tools built around JavaScript cannot see them.

Decompilers lift low-level bytecode back into readable source code, which lets analysts reason about program behavior, audit third-party dependencies, and detect malicious logic. Existing Wasm decompilers include wasm2c and wasm-decompile, both from the WebAssembly Binary Toolkit. Their output, however, is verbose and poorly typed, and it often cannot be recompiled. In that output, variables no longer have meaningful names, data structures are reduced to raw memory offsets, and low-level artifacts obscure control flow.

Because large language models (LLMs) perform well at understanding and generating code, they may be able to turn raw bytecode into human-readable source code. But LLMs hallucinate, struggle with long binaries, and lack the precise semantics that a correctness guarantee requires.

WasmLift is a hybrid approach to Wasm decompilation that pairs static analysis with an LLM. An LLM tends to get facts such as types and memory layouts wrong, and static analysis can recover them. Static tools cannot produce readable structure, but an LLM can. This paper makes three contributions:

- A decompilation pipeline in which an LLM generates code grounded in the type and memory-layout facts that static analysis recovers.
- An iterative repair loop that revises the generated code until it compiles and passes differential tests.
- Evidence from 1,500 real-world Wasm binaries that WasmLift improves readability and correctness over existing tools.
