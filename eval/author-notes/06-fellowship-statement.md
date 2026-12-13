Fictional author answers for benchmark sample 06 (all people, tools, and numbers are invented for testing).

- Origin: in my third undergraduate year, a buffer over-read in the PDF parser of a student project I maintained let a classmate read another user's session token; it took me two weeks to find why.
- PhD tool: WasmTyper (type recovery for WebAssembly), ICSE 2024; the follow-up on memory-safety checks appeared at USENIX Security 2025; a third paper at FSE 2025.
- A security team at a cloud provider runs WasmTyper in its module-scanning pipeline; the public release has about 140 forks.
- Supervision: co-supervised two Master's theses and four honours projects; one honours student's results on Rust-to-Wasm compilation became a section of the FSE 2025 paper.
- Pilot for the fellowship: 11 of 60 Copilot-generated C functions we tested had a memory-safety bug, mostly missing bounds checks.
- Plan: detect and repair these bugs at suggestion time, before the developer accepts the change.
- Host: the school's partnership with two local software companies gives access to production code from year one.
