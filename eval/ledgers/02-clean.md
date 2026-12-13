SECTION: introduction of a security paper on decompiling WebAssembly with program analysis and LLMs (top-tier security conference); American spelling
MODE: clean
LENGTH: about 289 words, never more than 303 words
FROZEN: WebAssembly (Wasm), abbreviation defined at its first use; Wasmtime; WasmEdge; JavaScript; cryptojacking; wasm2c; wasm-decompile; WebAssembly Binary Toolkit; large language models (LLMs), abbreviation defined at its first use; WasmLift; program analysis; static analysis; differential tests; 1,500

LEDGER:
P1 | context | WebAssembly (Wasm) | original purpose: compute-heavy code running at close to native speed inside browsers | - | hedge: none | rel: - | cite: none in draft | num: -
P1 | context | Wasm now | also used for video editors, games, serverless functions, and smart contracts on blockchains | - | hedge: none | rel: widens P1-1 | cite: none in draft | num: -
P1 | context | platform support | every major browser runs Wasm; standalone runtimes Wasmtime and WasmEdge carry it well outside the browser | - | hedge: none | rel: - | cite: none in draft | num: -
P2 | context | Wasm modules | shipped in compact binary form, so they are hard to inspect | - | hedge: none | rel: reason for P2-2 | cite: - | num: -
P2 | context (threat) | cryptojacking code, malware loaders hidden by obfuscation, and third-party modules with vulnerabilities | turn up inside Wasm binaries more and more often, out of reach of analysis tools built for JavaScript | - | hedge: none | rel: follows from P2-1 | cite: none in draft | num: - | note: the trend has no source in the draft
P3 | definition | decompilers | recover readable source from low-level bytecode, so analysts can work out what a program does, check the third-party code it depends on, and find malicious logic | - | hedge: none | rel: answer to the inspection problem in P2 | cite: - | num: -
P3 | gap (prior work) | current Wasm decompilers, e.g. wasm2c and wasm-decompile from the WebAssembly Binary Toolkit | output is bloated and weakly typed, and often fails to recompile | - | hedge: "often" | rel: limits P3-1 | cite: none in draft | num: -
P3 | gap | output of these decompilers | variable names are gone; data structures turn into bare offsets into memory; low-level residue hides the control flow | - | hedge: none | rel: details P3-2 | cite: - | num: -
P4 | context | large language models (LLMs) | do well at understanding and writing code | - | hedge: none | rel: - | cite: none in draft | num: -
P4 | gap | LLMs used as decompilers | hard to apply: they hallucinate, fail on long binaries, and do not have the exact semantics that a correctness guarantee needs | - | hedge: none | rel: contrasts with P4-1 | cite: - | num: -
P5 | aim | this paper: WasmLift | a hybrid that pairs program analysis with LLMs | - | hedge: none | rel: answers P3-2 and P4-2 | cite: - | num: -
P5 | method (central idea) | split of work | static analysis supplies memory layouts and types, which LLMs tend to get wrong; the LLM supplies readable structure, which static tools cannot produce | - | hedge: "tends to" | rel: why P5-1 works | cite: - | num: -
P5 | contribution | WasmLift pipeline | conditions the LLM's output on the type and layout facts that static analysis found | - | hedge: none | rel: implements P5-2 | cite: - | num: -
P5 | contribution | iterative repair loop | guarantees that the output compiles and that differential tests pass | - | hedge: none | rel: - | cite: - | num: -
P5 | contribution (result) | WasmLift, tested on 1,500 Wasm binaries from real software | large gains in readability and in correctness | vs. existing tools | hedge: none | rel: - | cite: - | num: 1,500 | note: the existing tools, the measures, and the figures are not specified
