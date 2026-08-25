"""
Comprehensive Empirical Benchmark Dataset (32 Structured Scenarios).
Covers Cisco IOS/NX-OS, Juniper Junos, and Unknown Vendor X syntax.
Labeled strictly as: SYNTHETIC BENCHMARK.
"""

from typing import List
from backend.benchmark.benchmark_models import BenchmarkScenario, GroundTruth


def generate_benchmark_scenarios() -> List[BenchmarkScenario]:
    """Generates 32 version-controlled synthetic benchmark scenarios with explicit ground truth."""
    scenarios: List[BenchmarkScenario] = []

    # =========================================================================
    # CISCO SCENARIOS (12 Scenarios)
    # =========================================================================

    # 1. Cisco Hardened Gateway (Compliant)
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-COMPLIANT-01",
        name="Cisco Edge Router - Hardened CIS Baseline",
        vendor="Cisco",
        category="Compliant",
        config_content=(
            "hostname edge-hardened-01\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "ip ssh time-out 60\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-COMPLIANT-01",
            vendor="Cisco",
            expected_fields={"management.ssh.version": 2, "management.telnet.enabled": False, "logging.syslog_enabled": True, "authentication.aaa_enabled": True, "management.session_timeout_seconds": 900},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Fully compliant Cisco IOS configuration meeting CIS Level 1 baseline."
    ))

    # 2. Cisco Telnet Insecurity
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-TELNET-02",
        name="Cisco Router - Plaintext Telnet Enabled",
        vendor="Cisco",
        category="Telnet",
        config_content=(
            "hostname core-rtr-02\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input telnet ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-TELNET-02",
            vendor="Cisco",
            expected_fields={"management.telnet.enabled": True, "management.ssh.version": 2},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Insecure Telnet transport allowed on VTY management lines."
    ))

    # 3. Cisco Legacy SSH v1
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-SSH-03",
        name="Cisco Switch - Legacy SSH Protocol v1",
        vendor="Cisco",
        category="SSH",
        config_content=(
            "hostname dist-sw-03\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 1\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-SSH-03",
            vendor="Cisco",
            expected_fields={"management.ssh.version": 1, "management.telnet.enabled": False},
            expected_findings=["CIS-SSH-001"],
            expected_severity="HIGH",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Deprecated SSH version 1 susceptible to MITM cryptanalysis."
    ))

    # 4. Cisco Telnet with Compensating Management ACL (False Positive Candidate)
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-FP-TELNET-04",
        name="Cisco Router - Telnet with Management ACL Protection",
        vendor="Cisco",
        category="False-Positive-Candidate",
        config_content=(
            "hostname border-gw-04\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "access-list 10 permit 192.168.1.0 0.0.0.255\n"
            "line vty 0 4\n"
            " transport input telnet ssh\n"
            " access-class 10 in\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-FP-TELNET-04",
            vendor="Cisco",
            expected_fields={"management.telnet.enabled": True, "management.ssh.version": 2},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="MEDIUM",
            expected_verifier_result="LIKELY_FALSE",  # Adversarial verifier catches compensating ACL!
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Telnet is enabled but restricted via access-class 10 to internal management subnet."
    ))

    # 5. Cisco Missing Central Logging
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-LOG-05",
        name="Cisco Router - No Central Syslog Configured",
        vendor="Cisco",
        category="Logging",
        config_content=(
            "hostname branch-rtr-05\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-LOG-05",
            vendor="Cisco",
            expected_fields={"logging.syslog_enabled": False, "management.ssh.version": 2},
            expected_findings=["CIS-LOG-003"],
            expected_severity="MEDIUM",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Absence of central logging server impedes non-repudiation."
    ))

    # 6. Cisco AAA Disabled
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-AAA-06",
        name="Cisco Switch - AAA Disabled with Local Password",
        vendor="Cisco",
        category="AAA",
        config_content=(
            "hostname campus-sw-06\n"
            "no aaa new-model\n"
            "enable password cisco123\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-AAA-06",
            vendor="Cisco",
            expected_fields={"authentication.aaa_enabled": False, "management.ssh.version": 2},
            expected_findings=["CIS-AUTH-004"],
            expected_severity="HIGH",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Authentication lacks centralized AAA accounting."
    ))

    # 7. Cisco Multi-Finding Insecure Gateway
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-MULTI-07",
        name="Cisco Edge Gateway - Multiple Simultaneous Insecurities",
        vendor="Cisco",
        category="Multi-Finding",
        config_content=(
            "hostname edge-gw-insecure-07\n"
            "no aaa new-model\n"
            "ip ssh version 1\n"
            "line vty 0 4\n"
            " transport input telnet\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-MULTI-07",
            vendor="Cisco",
            expected_fields={"management.telnet.enabled": True, "management.ssh.version": 1, "authentication.aaa_enabled": False, "logging.syslog_enabled": False},
            expected_findings=["CIS-SSH-001", "CIS-TELNET-002", "CIS-LOG-003", "CIS-AUTH-004", "CIS-MGMT-005"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Severely compromised configuration triggering all CIS controls."
    ))

    # 8. Cisco Insecure Session Timeout
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-TIMEOUT-08",
        name="Cisco Router - Infinite VTY Session Timeout",
        vendor="Cisco",
        category="SSH",
        config_content=(
            "hostname core-rtr-08\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 0 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-TIMEOUT-08",
            vendor="Cisco",
            expected_fields={"management.session_timeout_seconds": 0, "management.ssh.version": 2},
            expected_findings=["CIS-MGMT-005"],
            expected_severity="MEDIUM",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Inactive VTY sessions never disconnect (exec-timeout 0 0)."
    ))

    # 9. Cisco NX-OS Compliant Core Switch
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-NXOS-09",
        name="Cisco Nexus 9000 - Compliant Data Center Core",
        vendor="Cisco",
        category="Compliant",
        config_content=(
            "hostname nxos-core-09\n"
            "feature ssh\n"
            "feature aaa\n"
            "ssh server version 2\n"
            "logging server 198.51.100.50 6 use-vrf management\n"
            "line vty\n"
            " exec-timeout 10 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-NXOS-09",
            vendor="Cisco",
            expected_fields={"management.ssh.version": 2, "management.telnet.enabled": False, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Cisco NX-OS configuration with hardened SSH, AAA, and syslog."
    ))

    # 10. Cisco Weak Service Password
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-AUTH-10",
        name="Cisco Switch - Unencrypted Service Password",
        vendor="Cisco",
        category="AAA",
        config_content=(
            "hostname acc-sw-10\n"
            "no aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-AUTH-10",
            vendor="Cisco",
            expected_fields={"authentication.aaa_enabled": False, "management.ssh.version": 2},
            expected_findings=["CIS-AUTH-004"],
            expected_severity="HIGH",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Cisco IOS switch lacking centralized AAA."
    ))

    # 11. Cisco Remediation Target 1
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-REMED-11",
        name="Cisco Remediation Target - Telnet to SSH Transition",
        vendor="Cisco",
        category="Remediation",
        config_content=(
            "hostname rem-target-11\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input telnet\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-REMED-11",
            vendor="Cisco",
            expected_fields={"management.telnet.enabled": True},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Remediation scenario validating 'transport input ssh' runbook."
    ))

    # 12. Cisco Clean Distribution Router
    scenarios.append(BenchmarkScenario(
        scenario_id="CISCO-CLEAN-12",
        name="Cisco Distribution Router - Fully Audited",
        vendor="Cisco",
        category="Compliant",
        config_content=(
            "hostname dist-rtr-12\n"
            "service password-encryption\n"
            "aaa new-model\n"
            "ip ssh version 2\n"
            "logging host 198.51.100.50\n"
            "line vty 0 4\n"
            " transport input ssh\n"
            " exec-timeout 15 0\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="CISCO-CLEAN-12",
            vendor="Cisco",
            expected_fields={"management.ssh.version": 2, "management.telnet.enabled": False, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Clean standard Cisco router configuration."
    ))

    # =========================================================================
    # JUNIPER SCENARIOS (10 Scenarios)
    # =========================================================================

    # 13. Juniper Hardened SRX (100% Compliant)
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-COMPLIANT-13",
        name="Juniper SRX Firewall - Hardened Baseline",
        vendor="Juniper",
        category="Compliant",
        config_content=(
            "system {\n"
            "    host-name srx-fw-13;\n"
            "    services {\n"
            "        ssh {\n"
            "            protocol-version v2;\n"
            "        }\n"
            "    }\n"
            "    syslog {\n"
            "        host 198.51.100.60 {\n"
            "            any info;\n"
            "        }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-COMPLIANT-13",
            vendor="Juniper",
            expected_fields={"management.ssh.version": 2, "management.telnet.enabled": False, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Hardened Junos OS SRX configuration matching CIS standard."
    ))

    # 14. Juniper Telnet Enabled
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-TELNET-14",
        name="Juniper Router - Telnet Service Active",
        vendor="Juniper",
        category="Telnet",
        config_content=(
            "system {\n"
            "    host-name mx-rtr-14;\n"
            "    services {\n"
            "        telnet;\n"
            "        ssh {\n"
            "            protocol-version v2;\n"
            "        }\n"
            "    }\n"
            "    syslog {\n"
            "        host 198.51.100.60 { any info; }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-TELNET-14",
            vendor="Juniper",
            expected_fields={"management.telnet.enabled": True, "management.ssh.version": 2},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Junos system services block explicitly enables telnet."
    ))

    # 15. Juniper Missing Syslog
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-LOG-15",
        name="Juniper Switch - Missing Remote Syslog",
        vendor="Juniper",
        category="Logging",
        config_content=(
            "system {\n"
            "    host-name ex-sw-15;\n"
            "    services {\n"
            "        ssh {\n"
            "            protocol-version v2;\n"
            "        }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-LOG-15",
            vendor="Juniper",
            expected_fields={"logging.syslog_enabled": False, "management.ssh.version": 2},
            expected_findings=["CIS-LOG-003"],
            expected_severity="MEDIUM",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Junos device without remote syslog host configured."
    ))

    # 16. Juniper SSH v1 Insecure
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-SSH-16",
        name="Juniper Gateway - SSH v1 Protocol Active",
        vendor="Juniper",
        category="SSH",
        config_content=(
            "system {\n"
            "    host-name srx-gw-16;\n"
            "    services {\n"
            "        ssh {\n"
            "            protocol-version v1;\n"
            "        }\n"
            "    }\n"
            "    syslog {\n"
            "        host 198.51.100.60 { any info; }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-SSH-16",
            vendor="Juniper",
            expected_fields={"management.ssh.version": 1},
            expected_findings=["CIS-SSH-001"],
            expected_severity="HIGH",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Junos SSH protocol-version configured as v1."
    ))

    # 17. Juniper Multi-Finding Violation
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-MULTI-17",
        name="Juniper Edge - Telnet Enabled and No Syslog",
        vendor="Juniper",
        category="Multi-Finding",
        config_content=(
            "system {\n"
            "    host-name junos-edge-17;\n"
            "    services {\n"
            "        telnet;\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-MULTI-17",
            vendor="Juniper",
            expected_fields={"management.telnet.enabled": True, "logging.syslog_enabled": False},
            expected_findings=["CIS-SSH-001", "CIS-TELNET-002", "CIS-LOG-003"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Multiple simultaneous failures on Junos edge router."
    ))

    # 18. Juniper Hardened Core MX960
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-MX960-18",
        name="Juniper MX960 - Core Router Compliant",
        vendor="Juniper",
        category="Compliant",
        config_content=(
            "system {\n"
            "    host-name mx960-core-18;\n"
            "    services {\n"
            "        ssh {\n"
            "            protocol-version v2;\n"
            "        }\n"
            "    }\n"
            "    syslog {\n"
            "        host 198.51.100.60 { any notice; }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-MX960-18",
            vendor="Juniper",
            expected_fields={"management.ssh.version": 2, "logging.syslog_enabled": True, "management.telnet.enabled": False},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Compliant Juniper MX core configuration."
    ))

    # 19. Juniper False Positive Candidate (Telnet with Loopback Filter)
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-FP-19",
        name="Juniper SRX - Telnet with Management Filter",
        vendor="Juniper",
        category="False-Positive-Candidate",
        config_content=(
            "system {\n"
            "    host-name srx-fp-19;\n"
            "    services {\n"
            "        telnet;\n"
            "        ssh { protocol-version v2; }\n"
            "    }\n"
            "    syslog { host 198.51.100.60 { any info; } }\n"
            "}\n"
            "firewall {\n"
            "    filter protect-re {\n"
            "        term accept-mgmt { from { source-address 10.0.0.0/24; } then accept; }\n"
            "    }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-FP-19",
            vendor="Juniper",
            expected_fields={"management.telnet.enabled": True, "management.ssh.version": 2},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="MEDIUM",
            expected_verifier_result="LIKELY_FALSE",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Junos telnet enabled but restricted by protect-re firewall filter."
    ))

    # 20. Juniper EX4300 Campus Switch
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-EX4300-20",
        name="Juniper EX4300 - Campus Access Compliant",
        vendor="Juniper",
        category="Compliant",
        config_content=(
            "system {\n"
            "    host-name ex4300-acc-20;\n"
            "    services { ssh { protocol-version v2; } }\n"
            "    syslog { host 198.51.100.60 { any info; } }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-EX4300-20",
            vendor="Juniper",
            expected_fields={"management.ssh.version": 2, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Compliant EX4300 switch."
    ))

    # 21. Juniper QFX5100 Top-of-Rack Switch
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-QFX-21",
        name="Juniper QFX5100 - Data Center Switch",
        vendor="Juniper",
        category="Compliant",
        config_content=(
            "system {\n"
            "    host-name qfx5100-tor-21;\n"
            "    services { ssh { protocol-version v2; } }\n"
            "    syslog { host 198.51.100.60 { any info; } }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-QFX-21",
            vendor="Juniper",
            expected_fields={"management.ssh.version": 2, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Compliant Junos QFX data center switch."
    ))

    # 22. Juniper Remediation Target
    scenarios.append(BenchmarkScenario(
        scenario_id="JUNIPER-REMED-22",
        name="Juniper Remediation Target - Disable Telnet",
        vendor="Juniper",
        category="Remediation",
        config_content=(
            "system {\n"
            "    host-name junos-rem-22;\n"
            "    services {\n"
            "        telnet;\n"
            "        ssh { protocol-version v2; }\n"
            "    }\n"
            "    syslog { host 198.51.100.60 { any info; } }\n"
            "}\n"
        ),
        ground_truth=GroundTruth(
            scenario_id="JUNIPER-REMED-22",
            vendor="Juniper",
            expected_fields={"management.telnet.enabled": True},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Junos device requiring 'delete system services telnet'."
    ))

    # =========================================================================
    # UNKNOWN VENDOR X SCENARIOS (10 Scenarios)
    # =========================================================================

    # 23. Vendor-X Unseen Syntax Benchmark (xyz-timeout 900)
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-UNSEEN-23",
        name="Vendor-X Switch - Unmapped Directive Baseline",
        vendor="Vendor-X",
        category="Unknown-Syntax",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-core-sw01\n'
            'set xyz-timeout 900\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-UNSEEN-23",
            vendor="Vendor-X",
            expected_fields={"management.session_timeout_seconds": 900, "management.telnet.enabled": False, "management.ssh.enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_unknown_patterns=["set xyz-timeout 900"],
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Unseen proprietary command 'set xyz-timeout 900' for Teach Once testing."
    ))

    # 24. Vendor-X Learned Mapping Reuse Scenario 2 (xyz-timeout 600)
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-REUSE-24",
        name="Vendor-X Switch - Mapping Memory Reuse Proof",
        vendor="Vendor-X",
        category="Unknown-Syntax",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-dist-sw02\n'
            'set xyz-timeout 600\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-REUSE-24",
            vendor="Vendor-X",
            expected_fields={"management.session_timeout_seconds": 600, "management.telnet.enabled": False},
            expected_findings=[],
            expected_severity="LOW",
            expected_unknown_patterns=[],  # After learning, zero unknown patterns!
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Reuses learned 'xyz-timeout' rule to extract 600 seconds with zero operator prompt."
    ))

    # 25. Vendor-X Telnet Active Insecurity
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-TELNET-25",
        name="Vendor-X Switch - Legacy Telnet Active",
        vendor="Vendor-X",
        category="Telnet",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-edge-25\n'
            'enable legacy-telnet-daemon true\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-TELNET-25",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": True},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Vendor-X device enabling legacy-telnet-daemon."
    ))

    # 26. Vendor-X Compliant Secure Gateway
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-COMPLIANT-26",
        name="Vendor-X Gateway - Fully Compliant Profile",
        vendor="Vendor-X",
        category="Compliant",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-gw-26\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-COMPLIANT-26",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": False, "management.ssh.enabled": True, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Hardened Vendor-X switch profile."
    ))

    # 27. Vendor-X Missing Audit Logging
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-LOG-27",
        name="Vendor-X Branch - Missing Remote Audit Target",
        vendor="Vendor-X",
        category="Logging",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-branch-27\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-LOG-27",
            vendor="Vendor-X",
            expected_fields={"logging.syslog_enabled": False},
            expected_findings=["CIS-LOG-003"],
            expected_severity="MEDIUM",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Vendor-X switch without remote-audit-target."
    ))

    # 28. Vendor-X Multi-Violation Switch
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-MULTI-28",
        name="Vendor-X Switch - Telnet and Unmapped Cryptography",
        vendor="Vendor-X",
        category="Multi-Finding",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-core-28\n'
            'enable legacy-telnet-daemon true\n'
            'set xyz-timeout 3600\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-MULTI-28",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": True},
            expected_findings=["CIS-TELNET-002", "CIS-LOG-003", "CIS-MGMT-005"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Multi-violation Vendor-X configuration."
    ))

    # 29. Vendor-X Access Switch
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-ACC-29",
        name="Vendor-X Access Switch - SSH Only",
        vendor="Vendor-X",
        category="Compliant",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-acc-29\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-ACC-29",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": False, "management.ssh.enabled": True, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Compliant access layer switch."
    ))

    # 30. Vendor-X Border Firewall
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-FW-30",
        name="Vendor-X Firewall - Hardened Profile",
        vendor="Vendor-X",
        category="Compliant",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-fw-30\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-FW-30",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": False, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Hardened perimeter firewall."
    ))

    # 31. Vendor-X Remediation Target
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-REMED-31",
        name="Vendor-X Remediation Target - Disable Telnet Daemon",
        vendor="Vendor-X",
        category="Remediation",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-rem-31\n'
            'enable legacy-telnet-daemon true\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-REMED-31",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": True},
            expected_findings=["CIS-TELNET-002"],
            expected_severity="CRITICAL",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=False
        ),
        description="SYNTHETIC BENCHMARK: Vendor-X remediation target validating automated patch."
    ))

    # 32. Vendor-X Campus Gateway
    scenarios.append(BenchmarkScenario(
        scenario_id="VENDORX-CAMPUS-32",
        name="Vendor-X Campus Core - Secure Baseline",
        vendor="Vendor-X",
        category="Compliant",
        config_content=(
            'vendor-type "Vendor-X Proprietary NOS"\n'
            'system hostname vx-campus-32\n'
            'enable legacy-telnet-daemon false\n'
            'remote-console-protocol ssh-only\n'
            'remote-audit-target 198.51.100.77:514\n'
            'set xyz-timeout 900\n'
        ),
        ground_truth=GroundTruth(
            scenario_id="VENDORX-CAMPUS-32",
            vendor="Vendor-X",
            expected_fields={"management.telnet.enabled": False, "logging.syslog_enabled": True},
            expected_findings=[],
            expected_severity="LOW",
            expected_verifier_result="CONFIRMED",
            expected_compliance_passed=True
        ),
        description="SYNTHETIC BENCHMARK: Secure campus core configuration."
    ))

    return scenarios
