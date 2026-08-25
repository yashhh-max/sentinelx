# SentinelX System Architecture

## 1. High-Level Architecture Overview

SentinelX is architected with clear boundaries separating autonomous AI reasoning, deterministic compliance rules, data persistence, and real-time visualization.

```
+-----------------------------------------------------------------------------------+
|                            SENTINELX WEB CONTROL PLANE                            |
|           (Next.js 14 / React 18 / TypeScript / Tailwind CSS / @xyflow/react)    |
|                                                                                   |
|  +------------------------+  +------------------------+  +---------------------+  |
|  | Executive SOC Console  |  | Visual Agent Workflow  |  | Adaptive Training UI|  |
|  +------------------------+  +------------------------+  +---------------------+  |
+------------------------------------------+----------------------------------------+
                                           | HTTP / REST & SSE Event Stream
                                           v
+-----------------------------------------------------------------------------------+
|                             FASTAPI CORE BACKEND                                  |
|                                                                                   |
|  +------------------------+  +------------------------+  +---------------------+  |
|  |    API v1 Routers      |  | Real-Time Event Bus    |  | Evidence Ledger     |  |
|  +------------------------+  +------------------------+  +---------------------+  |
|                                           |                                       |
|  +----------------------------------------+------------------------------------+  |
|  |                         SENTINELX AGENT RUNTIME                             |  |
|  |                                                                             |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  | OrchestratorAgent |  | VendorIdentAgent  |  | ConfigIntelligenceAgent |  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  | NormalizationAgent|  | ComplianceAgent   |  | RiskAgent               |  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  | AdvVerifierAgent  |  | RemediationAgent  |  | LearningMemoryAgent     |  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  +----------------------------------------+------------------------------------+  |
|                                           |                                       |
|  +----------------------------------------v------------------------------------+  |
|  |                     LLM PROVIDER ABSTRACTION LAYER                          |  |
|  |                                                                             |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
|  |  | NVIDIA Nemotron   |  | Local Deterministic|  | OpenAI Fallback (Opt)  |  |  |
|  |  +-------------------+  +-------------------+  +-------------------------+  |  |
+-------------------------------------------+---------------------------------------+
                                            |
                                            v
+-----------------------------------------------------------------------------------+
|                              PERSISTENCE & STORAGE                                |
|        (PostgreSQL 16 / Async SQLAlchemy 2.0 / Local SQLite Fallback Engine)      |
|                                                                                   |
|  * Audits & Audit Files      * Normalized Configs        * Compliance Rules       |
|  * Security Findings         * Learned Vendor Mappings   * Hash Chain Records     |
+-----------------------------------------------------------------------------------+
```

## 2. Key Architectural Tenets
1. **Independent Agent Runtime**: We build our own agent orchestration layer rather than relying on external black-box frameworks.
2. **Provider Agnosticism**: Agents talk exclusively to `BaseLLMProvider`. Business logic never imports vendor SDKs directly.
3. **Deterministic Authority**: LLMs assist with semantic parsing, reasoning, adversarial challenges, and remediation templates. Final compliance PASS/FAIL outcomes are evaluated strictly by deterministic rule operators (`eq`, `gte`, `lte`, `in`).
4. **Credential Isolation**: Pre-call sanitization masks passwords, keys, and SNMP strings before external API requests.
