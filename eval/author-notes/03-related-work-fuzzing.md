Fictional author answers for benchmark sample 03 (all measurements are invented for testing).

- TitanFuzz and FuzzGPT target the APIs of PyTorch and TensorFlow and do not use coverage feedback when generating programs.
- In our 24-hour runs on GCC, Fuzz4All spent about 70% of its generation budget on inputs that only exercised already-covered code.
- ChatAFL uses the LLM to infer message grammars for protocol implementations; it does not target compilers or interpreters.
- Cost: at about $0.002 per generated input with GPT-4o-mini, one million inputs per day would cost about $2,000, so LLM fuzzers in practice generate orders of magnitude fewer inputs than AFL++.
- Our fuzzer summarizes uncovered branches as short natural-language hints and adds them to the next prompt.
