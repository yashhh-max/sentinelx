"""
Automated Test Suite for SentinelX Enterprise Management Portal.
Tests all management domains, server-side RBAC enforcement, policy simulator,
approval lifecycle, exceptions, integrations, agent telemetry, and unified search.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient
from app.services.management_seed_service import seed_management_data

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture(autouse=True)
async def seed_data(db_session):
    await seed_management_data(session_override=db_session)


async def test_management_overview(client: AsyncClient):
    res = await client.get("/api/v1/management/overview")
    assert res.status_code == 200
    data = res.json()
    assert "organization" in data
    assert data["organization"]["name"] == "SentinelX Demo Corp"
    assert "kpis" in data
    assert data["kpis"]["managed_devices"] >= 5
    assert data["kpis"]["compliance_posture_score"] > 0
    assert "critical_findings" in data["kpis"]
    assert "recent_management_events" in data


async def test_organization_profile(client: AsyncClient):
    res = await client.get("/api/v1/management/organization")
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "SentinelX Demo Corp"
    assert len(data["business_units"]) >= 3
    assert len(data["teams"]) >= 4


async def test_users_list_and_create(client: AsyncClient):
    # List
    res = await client.get("/api/v1/management/users")
    assert res.status_code == 200
    users = res.json()
    assert len(users) >= 5

    # Create user
    new_user = {
        "email": "new.analyst@sentinelx.local",
        "full_name": "Test Analyst",
        "role_name": "SECURITY_ANALYST",
        "team_id": "team-soc"
    }
    create_res = await client.post("/api/v1/management/users", json=new_user)
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["email"] == new_user["email"]

    # Toggle status
    toggle_res = await client.patch(
        f"/api/v1/management/users/{created['id']}/status",
        json={"status_value": "DISABLED"}
    )
    assert toggle_res.status_code == 200
    assert toggle_res.json()["status"] == "DISABLED"


async def test_teams_list(client: AsyncClient):
    res = await client.get("/api/v1/management/teams")
    assert res.status_code == 200
    teams = res.json()
    assert len(teams) >= 4
    team_names = [t["name"] for t in teams]
    assert "SOC Operations" in team_names
    assert "Network Security" in team_names


async def test_roles_and_permissions(client: AsyncClient):
    res = await client.get("/api/v1/management/roles")
    assert res.status_code == 200
    roles = res.json()
    assert len(roles) >= 8
    role_names = [r["name"] for r in roles]
    assert "SUPER_ADMIN" in role_names
    assert "SECURITY_ADMIN" in role_names
    assert "READ_ONLY" in role_names


async def test_devices_fleet_and_drift(client: AsyncClient):
    res = await client.get("/api/v1/management/devices")
    assert res.status_code == 200
    devices = res.json()
    assert len(devices) >= 5
    r17 = next(d for d in devices if d["id"] == "Router-17")
    assert r17["drift_detected"] is True
    assert r17["vendor"] == "cisco"
    assert r17["criticality"] == "CRITICAL"


async def test_vendors_management(client: AsyncClient):
    res = await client.get("/api/v1/management/vendors")
    assert res.status_code == 200
    vendors = res.json()
    assert len(vendors) >= 3
    v_ids = [v["vendor"] for v in vendors]
    assert "cisco" in v_ids
    assert "juniper" in v_ids
    assert "vendorx" in v_ids


async def test_policies_and_visual_builder(client: AsyncClient):
    # List policies
    res = await client.get("/api/v1/management/policies")
    assert res.status_code == 200
    policies = res.json()
    assert len(policies) >= 4

    # Create policy
    new_policy = {
        "policy_code": "POL-TEST-001",
        "name": "Enforce Test Rule",
        "description": "Test policy authored via Visual Policy Builder",
        "framework": "CIS",
        "severity": "HIGH",
        "vendor_scope": ["cisco"],
        "platform_scope": ["ios-xe"],
        "conditions": {
            "rules": [{"field": "service.ssh.version", "operator": "EQUALS", "value": 2}]
        },
        "remediation_template": "configure terminal\nip ssh version 2\nend"
    }
    create_res = await client.post("/api/v1/management/policies", json=new_policy)
    assert create_res.status_code == 201
    assert create_res.json()["policy_code"] == "POL-TEST-001"

    # Test policy with failing config
    test_fail_res = await client.post(
        "/api/v1/management/policies/test",
        json={
            "policy_code": "POL-TEST-001",
            "framework": "CIS",
            "vendor": "cisco",
            "conditions": new_policy["conditions"],
            "sample_config": "hostname Router-17\nip ssh version 1\nend"
        }
    )
    assert test_fail_res.status_code == 200
    assert test_fail_res.json()["verdict"] == "FAIL"

    # Test policy with passing config
    test_pass_res = await client.post(
        "/api/v1/management/policies/test",
        json={
            "policy_code": "POL-TEST-001",
            "framework": "CIS",
            "vendor": "cisco",
            "conditions": new_policy["conditions"],
            "sample_config": "hostname Router-17\nip ssh version 2\nend"
        }
    )
    assert test_pass_res.status_code == 200
    assert test_pass_res.json()["verdict"] == "PASS"


async def test_frameworks_coverage(client: AsyncClient):
    res = await client.get("/api/v1/management/frameworks")
    assert res.status_code == 200
    frameworks = res.json()
    assert len(frameworks) >= 4
    fw_ids = [f["id"] for f in frameworks]
    assert "CIS" in fw_ids
    assert "NIST" in fw_ids
    assert "DISA_STIG" in fw_ids


async def test_audit_schedules(client: AsyncClient):
    res = await client.get("/api/v1/management/schedules")
    assert res.status_code == 200
    schedules = res.json()
    assert len(schedules) >= 3

    # Trigger Run Now
    sch_id = schedules[0]["id"]
    trigger_res = await client.post(f"/api/v1/management/schedules/{sch_id}/run")
    assert trigger_res.status_code == 200
    assert trigger_res.json()["status"] == "TRIGGERED"


async def test_exceptions_lifecycle(client: AsyncClient):
    # List
    res = await client.get("/api/v1/management/exceptions")
    assert res.status_code == 200
    exceptions = res.json()
    assert len(exceptions) >= 1

    # Create exception request
    new_exc = {
        "finding_id": "FND-0022",
        "device_name": "Router-22",
        "control_id": "CIS-SNMP-001",
        "reason": "Legacy Monitoring Agent",
        "business_justification": "Required for legacy NOC monitoring till Q4",
        "compensating_control": "ACL restricted to internal monitoring server IP",
        "residual_risk": "LOW",
        "duration_days": 60
    }
    create_res = await client.post("/api/v1/management/exceptions", json=new_exc)
    assert create_res.status_code == 201
    created_id = create_res.json()["id"]

    # Review exception
    review_res = await client.post(
        f"/api/v1/management/exceptions/{created_id}/review",
        json={"status": "APPROVED", "notes": "Approved by CISO"}
    )
    assert review_res.status_code == 200
    assert review_res.json()["status"] == "APPROVED"


async def test_approvals_lifecycle(client: AsyncClient):
    # List approvals
    res = await client.get("/api/v1/management/approvals")
    assert res.status_code == 200
    approvals = res.json()
    assert len(approvals) >= 1
    pending = next(a for a in approvals if a["status"] == "PENDING")

    # Take action APPROVE
    action_res = await client.post(
        f"/api/v1/management/approvals/{pending['id']}/action",
        json={"decision": "APPROVE", "notes": "Approved for change window"}
    )
    assert action_res.status_code == 200
    assert action_res.json()["status"] == "APPROVED"


async def test_integrations_and_ping(client: AsyncClient):
    res = await client.get("/api/v1/management/integrations")
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 4
    splunk = next(i for i in items if i["type"] == "SIEM")

    # Test ping
    ping_res = await client.post(f"/api/v1/management/integrations/{splunk['id']}/test")
    assert ping_res.status_code == 200
    assert ping_res.json()["status"] == "CONNECTED"


async def test_api_keys_and_webhooks(client: AsyncClient):
    # API key creation
    new_key = {
        "name": "Test Key",
        "scopes": ["findings.read"],
        "expires_days": 90
    }
    res = await client.post("/api/v1/management/api-keys", json=new_key)
    assert res.status_code == 201
    data = res.json()
    assert "secret_token_once" in data
    assert data["secret_token_once"].startswith("snx_live_")

    # Webhooks list
    hook_res = await client.get("/api/v1/management/webhooks")
    assert hook_res.status_code == 200
    assert len(hook_res.json()) >= 1


async def test_agent_operations_telemetry(client: AsyncClient):
    res = await client.get("/api/v1/management/agents")
    assert res.status_code == 200
    agents = res.json()
    assert len(agents) == 14
    names = [a["name"] for a in agents]
    assert "Orchestrator" in names
    assert "SentinelX Copilot" in names
    assert "Copilot Guard" in names
    assert "Adversarial Verifier" in names


async def test_system_health(client: AsyncClient):
    res = await client.get("/api/v1/management/system-health")
    assert res.status_code == 200
    health = res.json()
    assert health["status"] == "HEALTHY"
    assert len(health["services"]) >= 8


async def test_management_audit_log(client: AsyncClient):
    res = await client.get("/api/v1/management/audit-log")
    assert res.status_code == 200
    logs = res.json()
    assert len(logs) >= 1


async def test_rbac_server_side_enforcement(client: AsyncClient):
    """
    Guarantees that a user with 'READ_ONLY' role is denied from performing
    privileged mutations, receiving HTTP 403 Forbidden.
    """
    headers = {
        "X-User-Role": "READ_ONLY",
        "X-User-Id": "readonly-auditor@sentinelx.local"
    }

    # Attempt to create a user with READ_ONLY role
    res = await client.post(
        "/api/v1/management/users",
        headers=headers,
        json={
            "email": "unauthorized@sentinelx.local",
            "full_name": "Unauthorized User",
            "role_name": "SUPER_ADMIN"
        }
    )
    assert res.status_code == 403
    assert "not authorized" in res.json()["detail"].lower()


async def test_unified_search(client: AsyncClient):
    # Search for Router-17
    res = await client.get("/api/v1/search?q=Router-17")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] >= 1
    hit_titles = [r["title"] for r in data["results"]]
    assert any("Router-17" in t for t in hit_titles)

    # Search for SSH
    ssh_res = await client.get("/api/v1/search?q=SSH")
    assert ssh_res.status_code == 200
    assert ssh_res.json()["count"] >= 1
