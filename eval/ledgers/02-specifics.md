SECTION: introduction of a security paper on decompiling WebAssembly with program analysis and LLMs (top-tier security conference); American spelling
MODE: specifics
LENGTH: about 381 words, never more than 419 words
FROZEN: WebAssembly (Wasm), abbreviation defined at its first use; Wasmtime; WasmEdge; JavaScript; cryptojacking; cryptominer; 2024; about 200,000; wasm2c; wasm-decompile; WebAssembly Binary Toolkit; 300 KB; about 41,000 lines of C; large language models (LLMs), abbreviation defined at its first use; GPT-4o; 23%; 400; WasmLift; program analysis; static analysis; differential tests; 1,500; npm; Chrome Web Store; WAPM registry; 92%; 87%; 16

LEDGER:
P1 | context | WebAssembly (Wasm) | original purpose: compute-heavy code running at close to native speed inside browsers | - | hedge: none | rel: - | cite: none in draft | num: -
P1 | context | Wasm now | also used for video editors, games, serverless functions, and smart contracts on blockchains | - | hedge: none | rel: widens P1-1 | cite: none in draft | num: -
P1 | context | platform support | every major browser runs Wasm; standalone runtimes Wasmtime and WasmEdge carry it well outside the browser | - | hedge: none | rel: - | cite: none in draft | num: -
P2 | context (case) | a Wasm module shipped with a browser extension that had about 200,000 users | in 2024 we found a cryptominer inside it; the JavaScript around it looked harmless | - | hedge: "about" | rel: one instance of P2-3 | cite: - | num: 2024; about 200,000
P2 | context | Wasm modules | shipped in compact binary form, so they are hard to inspect | - | hedge: none | rel: general reason behind P2-1 | cite: - | num: -
P2 | context (threat) | cryptojacking code, malware loaders hidden by obfuscation, and third-party modules with vulnerabilities | turn up inside Wasm binaries more and more often, out of reach of analysis tools built for JavaScript | - | hedge: none | rel: generalizes P2-1 | cite: none in draft | num: - | note: the trend has no source
P3 | definition | decompilers | recover readable source from low-level bytecode, so analysts can work out what a program does, check the third-party code it depends on, and find malicious logic | - | hedge: none | rel: answer to the inspection problem in P2 | cite: - | num: -
P3 | gap (prior work) | current Wasm decompilers, e.g. wasm2c and wasm-decompile from the WebAssembly Binary Toolkit | output often fails to recompile | - | hedge: "often" | rel: limits P3-1 | cite: none in draft | num: -
P3 | gap | wasm2c | turned the 300 KB module from P2-1 into about 41,000 lines of C | - | hedge: "about" | rel: shows how bloated the output gets | cite: - | num: 300 KB; about 41,000 lines of C
P3 | gap | wasm-decompile | recovers no struct types, so every field access appears as an offset from a base pointer | - | hedge: none | rel: shows the weak typing | cite: - | num: -
P3 | gap | output of both tools | variable names are gone; low-level residue hides the control flow | - | hedge: none | rel: adds to P3-3 and P3-4 | cite: - | num: -
P4 | context | large language models (LLMs) | do well at understanding and writing code | - | hedge: none | rel: - | cite: none in draft | num: -
P4 | gap (pilot) | GPT-4o, asked in our pilot to decompile functions directly | its code recompiled for only 23% of 400 functions | - | hedge: none | rel: contrasts with P4-1 | cite: - | num: 23%; 400
P4 | gap | LLMs used as decompilers | they hallucinate, fail on long binaries, and do not have the exact semantics that a correctness guarantee needs | - | hedge: none | rel: reasons for the difficulty that P4-2 measures | cite: - | num: -
P5 | aim | this paper: WasmLift | a hybrid that pairs program analysis with LLMs | - | hedge: none | rel: answers P3 and P4 | cite: - | num: -
P5 | method (central idea) | split of work | static analysis supplies memory layouts and types, which LLMs tend to get wrong; the LLM supplies readable structure, which static tools cannot produce | - | hedge: "tends to" | rel: why P5-1 works | cite: - | num: -
P5 | contribution | WasmLift pipeline | conditions the LLM's output on the type and layout facts that static analysis found | - | hedge: none | rel: implements P5-2 | cite: - | num: -
P5 | contribution | iterative repair loop | reworks generated code against compiler errors and differential-test failures | - | hedge: none | rel: outcome in P5-6 | cite: - | num: - | note: not a guarantee; some functions still fail (P5-6)
P5 | method | evaluation set | 1,500 Wasm binaries from real software, drawn from npm packages, Chrome Web Store extensions, and the WAPM registry | - | hedge: none | rel: - | cite: - | num: 1,500
P5 | result | WasmLift output | recompiles for 92% of functions; 87% pass differential tests | correct more often than existing tools' output | hedge: none | rel: - | cite: - | num: 92%; 87% | note: baseline figures and the function set are not specified; do not set these rates against the 23% in P4-2
P5 | result | readability | 16 security analysts, in a blind comparison, rated WasmLift's output well above that of existing tools | - | hedge: none | rel: - | cite: - | num: 16 | note: size of the difference not specified
