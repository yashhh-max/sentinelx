# SIH 2026 Problem Statement: SIH26155
## AI-Driven Multi-Vendor Network Security Compliance Auditor

### 1. Problem Profile
- **Problem Statement ID**: SIH26155
- **Organization**: National Technical Research Organisation (NTRO)
- **Category**: Software
- **Theme**: Cybersecurity / Blockchain
- **Domain**: Heterogeneous Network Infrastructure Security & Automated Compliance Auditing

### 2. Context & Background
Modern enterprise and governmental critical information infrastructures (CII) deploy multi-vendor networks consisting of routers, switches, firewalls, and security gateways from vendors such as Cisco, Juniper, Fortinet, Palo Alto, Arista, and customized Network Operating Systems (NOS). 
Each vendor employs a distinct configuration syntax, hierarchical structuring, and naming convention for security controls.

### 3. Core Technical Challenges
1. **Heterogeneous Syntax Complexity**: Verifying a baseline security policy (e.g. disabling Telnet, enforcing SSHv2, configuring centralized syslog) requires writing and maintaining vendor-specific regex scripts that frequently break upon minor OS updates.
2. **High False Positive & False Negative Rates**: Traditional static audit scripts cannot evaluate contextual compensating controls (e.g., an ACL restricting access to an otherwise open management port), leading to audit fatigue and missed vulnerabilities.
3. **Previously Unseen Vendor Syntax**: When encountering new vendors or custom firmware, existing commercial scanners fail completely, throwing `UNKNOWN COMMAND` errors without the ability to adapt.
4. **Audit Provenance & Tamper-Evident Evidence**: Compliance audits in sensitive domains require cryptographic verification that configurations, findings, approvals, and remediation steps were not altered post-audit.

### 4. SentinelX Objective
SentinelX provides an autonomous multi-agent architecture that normalizes disparate syntax into a standardized security schema, executes deterministic compliance validation, challenges findings adversarially, generates actionable CLI remediation, maintains a tamper-evident audit hash ledger, and enables human-in-the-loop adaptive learning (*"Teach Once. Audit Forever"*).
