Significance. High-profile incidents such as SolarWinds, Log4Shell, and the xz Utils backdoor show the harm of compromised dependencies: millions of systems hit worldwide and billions of dollars in losses. Software depends heavily on a growing base of open-source code; an average application pulls in hundreds of third-party packages that widen the attack surface. In Australia, government services, critical infrastructure, and the growing technology industry are especially exposed to these attacks.

However, software composition analysis tools and vulnerability databases catch only known threats. A second weakness is that the current tools produce a very large number of alerts, many of which are false positives, so security teams suffer from alert fatigue.

This project will instead build a proactive framework to spot malicious dependency behaviour before harm occurs.

Innovation. The project will introduce behavioural fingerprinting, a new technique to model what package code is meant to do (its semantics) instead of matching syntactic signatures. Large language models will reason about why suspicious code is present and what it is for, which is expected to make detection more accurate and easier to explain. The project will assemble a benchmark of supply chain attacks seen in practice as a resource for other researchers.
