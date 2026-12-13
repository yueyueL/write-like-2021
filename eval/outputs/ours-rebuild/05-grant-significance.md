Significance. In the high-profile SolarWinds, Log4Shell, and xz Utils backdoor incidents, compromised dependencies hit millions of systems worldwide and caused billions of dollars in losses. Software today relies ever more heavily on open-source code, and an average application pulls in hundreds of third-party packages, which keeps widening the attack surface. In Australia, government services, critical infrastructure, and the growing tech industry are especially exposed to these attacks.

Software composition analysis tools and vulnerability databases catch only known threats. Current tools also raise very large numbers of alerts, many of them false positives, and security teams suffer alert fatigue.

To address both gaps, this project will build a proactive framework that spots dependencies behaving maliciously before any harm is done.

Innovation. The project will introduce behavioural fingerprinting, a new technique that models what package code is meant to do (its semantics) instead of matching syntactic signatures. It will have large language models reason about why suspicious code is there and what it is for, so that detection is more accurate and easier to explain. It will also assemble a benchmark of supply chain attacks seen in practice for other researchers to use.
