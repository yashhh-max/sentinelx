"""
Deterministic Database Seeding Service for SentinelX Enterprise Management Portal.
Populates SentinelX Demo Corp with departments, users, teams, policies, devices,
schedules, exceptions, approvals, and integrations.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.management import (
    Organization,
    BusinessUnit,
    Team,
    Role,
    User,
    PolicyDefinition,
    PolicyVersion,
    AuditSchedule,
    ComplianceException,
    ApprovalRequest,
    IntegrationConfig,
    ApiKey,
    WebhookConfig,
    ManagementAuditLog,
    SystemNotification,
)
from app.models.audit import Device, Vendor
from app.core.rbac import ROLE_PERMISSIONS

logger = logging.getLogger(__name__)

DEMO_ORG_ID = "org-sentinelx-demo"


async def _seed_internal(session: AsyncSession):
    # Check if demo org exists
    stmt = select(Organization).where(Organization.id == DEMO_ORG_ID)
    res = await session.execute(stmt)
    existing_org = res.scalars().first()

    if existing_org:
        logger.info("SentinelX Management demo data already seeded.")
        return

    logger.info("Seeding SentinelX Enterprise Management Portal data...")
    if True:
        try:
            # 1. Organization
            org = Organization(
                id=DEMO_ORG_ID,
                name="SentinelX Demo Corp",
                slug="sentinelx-demo-corp",
                timezone="Asia/Kolkata",
                primary_contact_email="ciso@sentinelx.local",
                settings={
                    "risk_threshold_critical": 8.0,
                    "risk_threshold_high": 6.0,
                    "require_dual_approval_for_p1": True,
                    "copilot_auto_suggest_remediation": True,
                    "drift_auto_audit": True,
                }
            )
            session.add(org)

            # 2. Business Units
            bu_core = BusinessUnit(id="bu-core", organization_id=DEMO_ORG_ID, name="Core Infrastructure", code="CORE-INFRA", region="National (IN)")
            bu_sec = BusinessUnit(id="bu-sec", organization_id=DEMO_ORG_ID, name="SecOps Engineering", code="SECOPS", region="HQ New Delhi")
            bu_cloud = BusinessUnit(id="bu-cloud", organization_id=DEMO_ORG_ID, name="Edge & Multi-Cloud", code="CLOUD-EDGE", region="Global")
            session.add_all([bu_core, bu_sec, bu_cloud])

            # 3. Teams
            team_soc = Team(id="team-soc", organization_id=DEMO_ORG_ID, name="SOC Operations", description="24/7 Security Operations Center monitoring and incident triage.", manager_name="Rohan Mehta")
            team_netsec = Team(id="team-netsec", organization_id=DEMO_ORG_ID, name="Network Security", description="Perimeter firewalls, routers, cryptographic controls, and zero trust policies.", manager_name="Priya Sharma")
            team_comp = Team(id="team-compliance", organization_id=DEMO_ORG_ID, name="Compliance & Governance", description="Regulatory audits, CIS benchmarks, DISA STIG, and compliance waivers.", manager_name="Vikram Rao")
            team_infra = Team(id="team-infra", organization_id=DEMO_ORG_ID, name="Infrastructure Engineering", description="Core routing, switching fabric, and datacenter hardware lifecycle.", manager_name="Ananya Iyer")
            session.add_all([team_soc, team_netsec, team_comp, team_infra])

            # 4. Roles
            for role_name, perms in ROLE_PERMISSIONS.items():
                role_obj = Role(
                    name=role_name,
                    description=f"Standard SentinelX role: {role_name}",
                    permissions=list(perms),
                    is_system=True
                )
                session.add(role_obj)

            # 5. Users
            users = [
                User(id="usr-admin", organization_id=DEMO_ORG_ID, email="admin@sentinelx.local", full_name="Arjun Varma", role_name="SUPER_ADMIN", team_id="team-soc", status="ACTIVE", mfa_enabled=True),
                User(id="usr-secops", organization_id=DEMO_ORG_ID, email="secops-admin@sentinelx.local", full_name="Priya Sharma", role_name="SECURITY_ADMIN", team_id="team-netsec", status="ACTIVE", mfa_enabled=True),
                User(id="usr-analyst", organization_id=DEMO_ORG_ID, email="analyst@sentinelx.local", full_name="Kavita Nair", role_name="SECURITY_ANALYST", team_id="team-soc", status="ACTIVE", mfa_enabled=True),
                User(id="usr-compliance", organization_id=DEMO_ORG_ID, email="compliance.lead@sentinelx.local", full_name="Vikram Rao", role_name="COMPLIANCE_MANAGER", team_id="team-comp", status="ACTIVE", mfa_enabled=True),
                User(id="usr-neteng", organization_id=DEMO_ORG_ID, email="neteng.lead@sentinelx.local", full_name="Sameer Joshi", role_name="NETWORK_ENGINEER", team_id="team-infra", status="ACTIVE", mfa_enabled=True),
                User(id="usr-auditor", organization_id=DEMO_ORG_ID, email="auditor@sentinelx.local", full_name="Sunil Sengupta", role_name="AUDITOR", team_id="team-comp", status="ACTIVE", mfa_enabled=True),
            ]
            session.add_all(users)

            # 6. Policies & Versions
            now = datetime.now(timezone.utc)
            pol1 = PolicyDefinition(
                id="pol-ssh-001",
                organization_id=DEMO_ORG_ID,
                policy_code="CIS-SSH-001",
                name="Enforce SSH Version 2 Protocol Across All Routers",
                description="Disallow legacy SSH Version 1 which contains known cryptographic vulnerabilities (CVE-2001-0144). Requires SSH Version 2.",
                framework="CIS",
                version=1,
                severity="CRITICAL",
                status="ACTIVE",
                vendor_scope=["cisco", "juniper", "vendorx"],
                platform_scope=["ios", "ios-xe", "junos"],
                conditions={
                    "operator": "AND",
                    "rules": [
                        {"field": "service.ssh.enabled", "operator": "EQUALS", "value": True},
                        {"field": "service.ssh.version", "operator": "EQUALS", "value": 2}
                    ]
                },
                remediation_template="configure terminal\nip ssh version 2\nend\nwrite memory",
                created_by="secops-admin@sentinelx.local"
            )
            v1_1 = PolicyVersion(
                id="ver-pol1-v1",
                policy_id="pol-ssh-001",
                version_number=1,
                conditions=pol1.conditions,
                change_summary="Initial CIS baseline enforcement for SSH protocol version.",
                created_by="secops-admin@sentinelx.local"
            )

            pol2 = PolicyDefinition(
                id="pol-snmp-002",
                organization_id=DEMO_ORG_ID,
                policy_code="CIS-SNMP-001",
                name="Disallow Insecure SNMP v1/v2c Community Strings",
                description="Prohibit plaintext community strings ('public' or 'private'). Enforce SNMPv3 with SHA authentication and AES encryption.",
                framework="CIS",
                version=1,
                severity="HIGH",
                status="ACTIVE",
                vendor_scope=["cisco", "juniper"],
                platform_scope=["ios", "ios-xe"],
                conditions={
                    "operator": "NOT_CONTAINS",
                    "field": "snmp.community_strings",
                    "values": ["public", "private"]
                },
                remediation_template="configure terminal\nno snmp-server community public\nno snmp-server community private\nend",
                created_by="secops-admin@sentinelx.local"
            )

            pol3 = PolicyDefinition(
                id="pol-ntp-003",
                organization_id=DEMO_ORG_ID,
                policy_code="CIS-NTP-001",
                name="Enforce Authenticated NTP Synchronization",
                description="Mandate secure NTP time synchronization against internal Stratum-1 servers to ensure accurate forensic audit logs.",
                framework="CIS",
                version=1,
                severity="MEDIUM",
                status="ACTIVE",
                vendor_scope=["cisco", "juniper"],
                platform_scope=["all"],
                conditions={
                    "operator": "GREATER_THAN",
                    "field": "ntp.servers.count",
                    "value": 1
                },
                remediation_template="configure terminal\nntp server 10.0.0.1 prefer\nntp authenticate\nend",
                created_by="secops-admin@sentinelx.local"
            )

            pol4 = PolicyDefinition(
                id="pol-bgp-004",
                organization_id=DEMO_ORG_ID,
                policy_code="NIST-SC-8",
                name="Require Cryptographic MD5 Authentication on BGP Peering",
                description="All external and internal BGP peer sessions must have TCP MD5 authentication signatures configured to prevent routing table spoofing.",
                framework="NIST",
                version=1,
                severity="HIGH",
                status="TESTING",
                vendor_scope=["cisco", "juniper"],
                platform_scope=["all"],
                conditions={
                    "operator": "EQUALS",
                    "field": "router.bgp.neighbor.password_required",
                    "value": True
                },
                created_by="neteng.lead@sentinelx.local"
            )

            session.add_all([pol1, v1_1, pol2, pol3, pol4])

            # 7. Audit Schedules
            sched1 = AuditSchedule(
                id="sch-daily-perimeter",
                organization_id=DEMO_ORG_ID,
                name="Daily Perimeter Gateway Audit",
                target_type="SPECIFIC_DEVICE",
                target_id="Router-17",
                framework="CIS",
                frequency="DAILY",
                status="ACTIVE",
                next_run=now + timedelta(hours=18),
                last_run=now - timedelta(hours=6)
            )
            sched2 = AuditSchedule(
                id="sch-weekly-fleet",
                organization_id=DEMO_ORG_ID,
                name="Weekly Fleet Compliance Sweep",
                target_type="ALL_DEVICES",
                framework="CIS",
                frequency="WEEKLY",
                status="ACTIVE",
                next_run=now + timedelta(days=3),
                last_run=now - timedelta(days=4)
            )
            sched3 = AuditSchedule(
                id="sch-config-drift",
                organization_id=DEMO_ORG_ID,
                name="Configuration-Drift Triggered Audit",
                target_type="ALL_DEVICES",
                framework="CIS",
                frequency="CONFIG_TRIGGERED",
                status="ACTIVE",
                next_run=None,
                last_run=now - timedelta(hours=2)
            )
            session.add_all([sched1, sched2, sched3])

            # 8. Exceptions
            exc1 = ComplianceException(
                id="EXC-2026-001",
                organization_id=DEMO_ORG_ID,
                finding_id="FND-0017",
                device_name="Router-17",
                control_id="CIS-SSH-001",
                reason="Legacy SCADA / OT Telemetry Collector Compatibility",
                business_justification="Legacy industrial telemetry sensor on interface GigabitEthernet0/1 only supports SSHv1 cryptographic handshake. Modernization hardware ordered for Q4 2026.",
                compensating_control="Router-17 management plane isolated onto dedicated Out-of-Band (OOB) VRF with hardware ACL permitting only single bastion host 10.100.4.15.",
                residual_risk="MEDIUM",
                status="APPROVED",
                owner_email="secops-admin@sentinelx.local",
                approver_email="ciso@sentinelx.local",
                expires_at=now + timedelta(days=90)
            )
            session.add(exc1)

            # 9. Approval Requests
            apr1 = ApprovalRequest(
                id="APR-2026-001",
                organization_id=DEMO_ORG_ID,
                finding_id="FND-0017",
                device_name="Router-17",
                requester_email="secops-admin@sentinelx.local",
                action_type="REMEDIATION",
                title="Enforce SSH Version 2 on Perimeter Router-17",
                description="Upgrade SSH daemon configuration to version 2, disable version 1 fallbacks, and refresh 2048-bit RSA host keys.",
                severity="CRITICAL",
                risk_score=9.2,
                blast_radius="Perimeter Gateway (Isolated)",
                cli_commands="configure terminal\nip ssh version 2\nip ssh time-out 60\nip ssh authentication-retries 3\nend\nwrite memory",
                rollback_commands="configure terminal\nip ssh version 1\nend\nwrite memory",
                status="PENDING",
                created_at=now - timedelta(hours=3)
            )
            apr2 = ApprovalRequest(
                id="APR-2026-002",
                organization_id=DEMO_ORG_ID,
                finding_id=None,
                device_name="Core-Switch-01",
                requester_email="neteng.lead@sentinelx.local",
                action_type="CONFIG_DEPLOY",
                title="Deploy Authenticated NTP Sync Baseline",
                description="Reconfigure system time to synchronize with redundant internal NTP Stratum-1 servers 10.0.0.1 and 10.0.0.2 with SHA authentication.",
                severity="MEDIUM",
                risk_score=5.4,
                blast_radius="Datacenter Core (Redundant Pair)",
                cli_commands="configure terminal\nntp server 10.0.0.1 prefer\nntp server 10.0.0.2\nend",
                rollback_commands="configure terminal\nno ntp server 10.0.0.1\nno ntp server 10.0.0.2\nend",
                status="APPROVED",
                approver_email="ciso@sentinelx.local",
                decision_notes="Approved for off-peak maintenance window.",
                created_at=now - timedelta(days=1),
                decided_at=now - timedelta(hours=14)
            )
            session.add_all([apr1, apr2])

            # 10. Integrations
            integrations = [
                IntegrationConfig(
                    id="int-splunk",
                    organization_id=DEMO_ORG_ID,
                    type="SIEM",
                    name="Splunk Enterprise HEC",
                    endpoint_url="https://splunk-hec.sentinelx.internal:8088/services/collector",
                    auth_type="BEARER_TOKEN",
                    credentials_masked="••••••••••••••••3f9a",
                    status="CONNECTED",
                    last_sync=now - timedelta(minutes=4),
                    events_forwarded=1420
                ),
                IntegrationConfig(
                    id="int-xsoar",
                    organization_id=DEMO_ORG_ID,
                    type="SOAR",
                    name="Palo Alto Cortex XSOAR",
                    endpoint_url="https://xsoar.sentinelx.internal/api/v1/incidents",
                    auth_type="API_KEY",
                    credentials_masked="••••••••••••••••7b1c",
                    status="CONNECTED",
                    last_sync=now - timedelta(minutes=12),
                    events_forwarded=84
                ),
                IntegrationConfig(
                    id="int-jira",
                    organization_id=DEMO_ORG_ID,
                    type="TICKETING",
                    name="Jira Service Management",
                    endpoint_url="https://jira.sentinelx.internal/rest/api/2/issue",
                    auth_type="BASIC",
                    credentials_masked="••••••••••••••••4a2d",
                    status="CONNECTED",
                    last_sync=now - timedelta(hours=1),
                    events_forwarded=219
                ),
                IntegrationConfig(
                    id="int-slack",
                    organization_id=DEMO_ORG_ID,
                    type="SLACK",
                    name="SecOps War Room (#sentinelx-alerts)",
                    endpoint_url="https://hooks.slack.com/services/T00/B00/XXXX",
                    auth_type="NONE",
                    credentials_masked="••••••••••••••••webh",
                    status="CONNECTED",
                    last_sync=now - timedelta(minutes=2),
                    events_forwarded=512
                ),
            ]
            session.add_all(integrations)

            # 11. API Keys
            key1 = ApiKey(
                id="key-siem-forwarder",
                organization_id=DEMO_ORG_ID,
                name="SIEM Event Forwarder Agent",
                key_hash="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                prefix="snx_live_a1b2c3",
                scopes=["findings.read", "audits.read", "reports.read"],
                status="ACTIVE",
                expires_at=now + timedelta(days=365),
                last_used_at=now - timedelta(minutes=5)
            )
            session.add(key1)

            # 12. Webhooks
            hook1 = WebhookConfig(
                id="whk-compliance-event",
                organization_id=DEMO_ORG_ID,
                url="https://gateway.sentinelx.internal/webhooks/audit-events",
                events=["audit.completed", "finding.critical", "approval.requested"],
                secret_hash="a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
                status="ACTIVE",
                deliveries_count=48,
                failure_count=0
            )
            session.add(hook1)

            # 13. Management Audit Logs
            logs = [
                ManagementAuditLog(
                    id="log-001",
                    organization_id=DEMO_ORG_ID,
                    actor_id="secops-admin@sentinelx.local",
                    actor_role="SECURITY_ADMIN",
                    action="POLICY_ACTIVATED",
                    resource_type="PolicyDefinition",
                    resource_id="pol-ssh-001",
                    details={"policy_code": "CIS-SSH-001", "version": 1},
                    status="SUCCESS",
                    correlation_id="corr-init-001",
                    timestamp=now - timedelta(days=5)
                ),
                ManagementAuditLog(
                    id="log-002",
                    organization_id=DEMO_ORG_ID,
                    actor_id="ciso@sentinelx.local",
                    actor_role="SUPER_ADMIN",
                    action="EXCEPTION_APPROVED",
                    resource_type="ComplianceException",
                    resource_id="EXC-2026-001",
                    details={"device": "Router-17", "control": "CIS-SSH-001", "duration_days": 90},
                    status="SUCCESS",
                    correlation_id="corr-init-002",
                    timestamp=now - timedelta(days=1)
                ),
                ManagementAuditLog(
                    id="log-003",
                    organization_id=DEMO_ORG_ID,
                    actor_id="secops-admin@sentinelx.local",
                    actor_role="SECURITY_ADMIN",
                    action="REMEDIATION_APPROVAL_REQUESTED",
                    resource_type="ApprovalRequest",
                    resource_id="APR-2026-001",
                    details={"device": "Router-17", "action": "Enforce SSHv2"},
                    status="SUCCESS",
                    correlation_id="corr-init-003",
                    timestamp=now - timedelta(hours=3)
                )
            ]
            session.add_all(logs)

            # 14. System Notifications
            notifications = [
                SystemNotification(
                    id="notif-001",
                    organization_id=DEMO_ORG_ID,
                    event_type="CRITICAL_FINDING",
                    title="Critical Finding on Router-17",
                    message="Router-17 failed control CIS-SSH-001 (SSH Version 1 enabled). Risk Score: 9.2.",
                    severity="CRITICAL",
                    link="/management/devices",
                    is_read=False,
                    created_at=now - timedelta(hours=2)
                ),
                SystemNotification(
                    id="notif-002",
                    organization_id=DEMO_ORG_ID,
                    event_type="APPROVAL_REQUESTED",
                    title="Pending Human Approval APR-2026-001",
                    message="SecOps requested remediation approval to enforce SSHv2 on perimeter Router-17.",
                    severity="WARNING",
                    link="/management/approvals",
                    is_read=False,
                    created_at=now - timedelta(hours=3)
                ),
                SystemNotification(
                    id="notif-003",
                    organization_id=DEMO_ORG_ID,
                    event_type="DEVICE_DRIFT",
                    title="Configuration Drift Detected",
                    message="Configuration drift detected on Router-17 (hash change in perimeter interface lines 143-146).",
                    severity="WARNING",
                    link="/management/devices",
                    is_read=False,
                    created_at=now - timedelta(hours=5)
                ),
                SystemNotification(
                    id="notif-004",
                    organization_id=DEMO_ORG_ID,
                    event_type="SYSTEM_INFO",
                    title="All 14 SentinelX Autonomous Agents Online",
                    message="Agent runtime and SHA-256 audit ledger operating at 100% integrity.",
                    severity="INFO",
                    link="/management/agents",
                    is_read=True,
                    created_at=now - timedelta(days=1)
                ),
            ]
            session.add_all(notifications)

            # 15. Ensure Vendors Exist
            vendor_specs = [
                ("cisco", "Cisco Systems", "cisco"),
                ("juniper", "Juniper Networks", "junos"),
                ("vendorx", "Vendor X", "vendorx"),
            ]
            for v_id, v_name, v_family in vendor_specs:
                v_res = await session.execute(select(Vendor).where(Vendor.id == v_id))
                if not v_res.scalars().first():
                    session.add(Vendor(id=v_id, name=v_name, slug=v_id, os_family=v_family, is_known=True))
            await session.flush()

            # 16. Ensure Fleet Devices Exist in Device Table
            fleet_devices = [
                ("Router-17", "10.0.1.1", "cisco", "router", "Cisco IOS-XE 15.7(3)M2", "CRITICAL"),
                ("Router-22", "10.0.1.2", "cisco", "router", "Cisco IOS-XR 7.3.2", "CRITICAL"),
                ("Core-Switch-01", "10.0.2.1", "cisco", "switch", "NX-OS 9.3(8)", "HIGH"),
                ("Juniper-Edge-01", "10.0.3.1", "juniper", "router", "Junos OS 20.4R3", "CRITICAL"),
                ("VendorX-01", "10.0.4.1", "vendorx", "router", "VX-OS 4.1.0", "MEDIUM"),
            ]
            for dev_id, ip, vendor, dtype, os_name, crit in fleet_devices:
                stmt = select(Device).where(Device.id == dev_id)
                res = await session.execute(stmt)
                if not res.scalars().first():
                    d = Device(
                        id=dev_id,
                        hostname=f"{dev_id.lower()}.sentinelx.internal",
                        ip_address=ip,
                        vendor_id=vendor,
                        device_type=dtype,
                        os_version=os_name,
                        criticality=crit,
                        environment="Production",
                        created_at=now
                    )
                    session.add(d)

            await session.commit()
            logger.info("SentinelX Enterprise Management demo data seeded successfully.")

        except Exception as e:
            logger.error(f"Error seeding management data: {e}", exc_info=True)
            await session.rollback()
            raise


async def seed_management_data(session_override: Optional[AsyncSession] = None):
    """Seeds deterministic management records if they do not already exist."""
    if session_override is not None:
        await _seed_internal(session_override)
    else:
        async with AsyncSessionLocal() as session:
            await _seed_internal(session)
