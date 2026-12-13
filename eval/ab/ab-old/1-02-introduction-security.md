WebAssembly (Wasm) was originally designed to run computation-heavy code in the browser at near-native speed, and it is now also used in video editors, games, serverless functions, and blockchain smart contracts. Every major browser supports it, and runtimes like Wasmtime and WasmEdge run it outside the browser.

Wasm modules ship as compact binaries, which makes them hard to inspect. Traditional analysis tools built for JavaScript cannot see inside these binaries, and cryptojacking scripts, obfuscated malware loaders, and vulnerable third-party modules increasingly hide there.

Decompilation helps by lifting low-level bytecode back to readable source code. Security analysts can then reason about program behavior, audit third-party dependencies, and detect malicious logic. However, the output of existing Wasm decompilers, such as wasm2c and wasm-decompile from the WebAssembly Binary Toolkit, is verbose and poorly typed, and in many cases it cannot be recompiled. Variable names carry no meaning, data structures are reduced to raw memory offsets, and low-level artifacts obscure the control flow.

Large language models (LLMs) have shown strong performance at understanding and generating code, which suggests they are a promising alternative for turning raw bytecode back into human-readable source code. But applying them to decompilation is not straightforward. LLMs hallucinate and have trouble with long binaries, and they lack the precise semantics needed to guarantee correctness.

We present WasmLift, a hybrid approach that combines static analysis with an LLM. Static analysis can recover facts such as types and memory layouts, which LLMs tend to get wrong. An LLM, in turn, can produce readable structure that static tools cannot. We make three contributions:

- We design a hybrid decompilation pipeline in which static analysis recovers type and memory-layout facts and the LLM's generation is grounded in them.
- We add an iterative repair loop that keeps fixing the generated code until it compiles and passes differential tests.
- We evaluate WasmLift on 1,500 real-world Wasm binaries and find that it improves readability and correctness over existing tools.
