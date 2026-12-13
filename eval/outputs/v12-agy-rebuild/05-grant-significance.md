Significance. SolarWinds, Log4Shell, and the xz Utils backdoor are high-profile incidents showing the harm of compromised dependencies, with millions of systems hit worldwide and billions of dollars in losses. Software today relies heavily and increasingly on open-source code; an average application pulls in hundreds of third-party packages, which keeps widening the attack surface. In Australia, government services, critical infrastructure, and the growing tech industry are especially exposed to these attacks.

Vulnerability databases and tools for software composition analysis catch only known threats; current tools also produce a very large number of alerts, many of them false positives, and security teams suffer alert fatigue.

In response, this project will build a proactive framework that detects dependencies behaving maliciously before any harm is done.

Innovation. Behavioural fingerprinting, a new technique the project will introduce, models the semantics of package code (what the code is meant to do) instead of matching syntactic signatures for known threats. Large language models will reason about why suspicious code exists and what it is for, a step expected to make detection more accurate and easier to explain. The project will assemble a benchmark of supply chain attacks seen in practice as a resource for other researchers.
