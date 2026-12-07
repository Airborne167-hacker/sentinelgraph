\# SentinelGraph



\*\*Reachability-based vulnerability prioritization + Kubernetes/AWS attack-path graph engine.\*\*



> Status: In active development (Day 1 of 90)



\## Problem



Traditional scanners flag hundreds of vulnerabilities with no sense of whether they're

actually reachable by an attacker, or what they lead to in a real cluster. SentinelGraph

combines code-level reachability analysis with infrastructure-level attack-path graphing

to answer one question: "Which vulnerabilities actually matter, and why?"



\## Architecture



(diagram coming in Phase 4)



\## Components

\- reachability-engine/ — call-graph + CVE reachability analysis

\- attack-path-engine/ — Kubernetes RBAC + AWS IAM attack-path graph (Neo4j)

\- dashboard/ — React + Cytoscape.js visualization

\- docker/ — local dev environment (Neo4j, test cluster configs)



\## License

MIT

