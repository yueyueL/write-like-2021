WebAssembly (Wasm) began as a way to get near-native speed for computationally intensive code in the browser. Today it is used in video editors, games, serverless functions, and blockchain smart contracts. All major browsers support it, and standalone runtimes, for example Wasmtime and WasmEdge, let it run outside the browser.

A Wasm module is distributed as a compact binary, which makes it hard to inspect, and attackers have noticed. Vulnerable third-party modules, obfuscated malware loaders, and cryptojacking scripts increasingly hide inside Wasm binaries, where they are invisible to traditional analysis tools that focus on JavaScript. Security analysts therefore need to know what a given Wasm module actually does.

Decompilation turns low-level bytecode into readable source code. Analysts can then use that code to reason about program behavior, to audit third-party dependencies, and to detect malicious logic. However, wasm2c and wasm-decompile from the WebAssembly Binary Toolkit, like other existing Wasm decompilers, produce code that is verbose and poorly typed, and that often cannot be recompiled. Variables lose meaningful names, low-level artifacts obscure control flow, and data structures are flattened into raw memory offsets.

Large language models (LLMs) have performed strongly at understanding and generating code, so they may be able to turn raw bytecode into human-readable source code. Applying them to decompilation is not straightforward. Models hallucinate and struggle with long binaries, and they lack the precise semantics needed to guarantee correctness.

We present WasmLift, a hybrid approach to Wasm decompilation that combines static analysis with an LLM. Static analysis can recover facts that an LLM tends to get wrong, such as types and memory layouts, and the LLM can then produce readable structure that static tools cannot. Our contributions are:

- WasmLift grounds LLM generation in facts about types and memory layouts that static analysis recovers.
- An iterative repair loop ensures that generated code compiles and passes differential tests.
- Across 1,500 real-world Wasm binaries, WasmLift produces more readable and more correct code than existing tools.
