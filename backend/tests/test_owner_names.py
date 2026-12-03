"""Records carry the owner's name, not just an id.

The UI used to print "User #2" because the only user-listing endpoint an
ordinary role can reach is /users/visible, which is scoped — a Risk Analyst
cannot look up the name of a control owned by someone else. Resolving the
name on the server fixes that for every role at once.
"""

import pytest


def _get(client, auth_headers, users, role, path):
    response = client.get(path, headers=auth_headers(users[role]))

    assert response.status_code == 200, response.text

    return response.json()


@pytest.mark.parametrize(
    "path,id_field,name_field",
    [
        ("/api/v1/risks/", "owner_id", "owner_name"),
        ("/api/v1/controls/", "owner_id", "owner_name"),
        ("/api/v1/evidence/", "uploaded_by", "uploaded_by_name"),
        ("/api/v1/audits/", "auditor_id", "auditor_name"),
        ("/api/v1/risk-treatments/", "owner_id", "owner_name"),
    ],
)
def test_list_endpoints_include_the_name(
    client, auth_headers, users, resource_data, path, id_field, name_field
):
    rows = _get(client, auth_headers, users, "admin", path)

    if not rows:
        # Nothing of this kind in the fixture organization; the schema test
        # below still proves the field is declared.
        pytest.skip(f"{path} has no rows in this fixture")

    for row in rows:
        assert name_field in row, f"{path} is missing {name_field}"
        assert row[name_field], f"{path} returned an empty {name_field}"
        assert isinstance(row[name_field], str)
        # The id stays, so nothing that relied on it breaks.
        assert row[id_field]


def test_the_name_matches_the_owner(
    client, auth_headers, users, resource_data
):
    risks = _get(client, auth_headers, users, "admin", "/api/v1/risks/")

    by_id = {user.id: user.full_name for user in users.values()}

    for risk in risks:
        if risk["owner_id"] in by_id:
            assert risk["owner_name"] == by_id[risk["owner_id"]]


@pytest.mark.parametrize("role", ["manager", "analyst", "auditor", "employee"])
def test_every_role_sees_names_not_ids(
    client, auth_headers, users, resource_data, role
):
    """The point of the fix: roles without the admin user list still get names."""

    rows = _get(client, auth_headers, users, role, "/api/v1/risks/")

    for row in rows:
        assert row["owner_name"], (
            f"{role} got a risk with no owner_name, so the UI would "
            f"fall back to 'User #{row['owner_id']}'"
        )


def test_a_single_record_carries_the_name_too(
    client, auth_headers, users, resource_data
):
    risk = resource_data["risks"]["admin"]

    body = _get(
        client, auth_headers, users, "admin", f"/api/v1/risks/{risk.id}"
    )

    assert body["owner_name"] == users["admin"].full_name


def test_user_list_exposes_the_reporting_line(
    client, auth_headers, users, resource_data
):
    """manager_id drives SUBORDINATES scoping, so an admin must be able to see it."""

    rows = _get(client, auth_headers, users, "admin", "/api/v1/users/")

    assert rows

    for row in rows:
        assert "manager_id" in row

    # At least one of the fixture users reports to somebody, and the value
    # points at a real user in the same organization.
    ids = {row["id"] for row in rows}
    managers = {
        row["manager_id"] for row in rows if row["manager_id"] is not None
    }

    assert managers, "no reporting lines in the fixture organization"
    assert managers <= ids


def test_every_response_schema_declares_its_name_field():
    """Covers kinds the fixture organization happens to have none of."""

    from app.schemas.audit import AuditResponse
    from app.schemas.control import ControlResponse
    from app.schemas.evidence import EvidenceResponse
    from app.schemas.risk import RiskResponse
    from app.schemas.risk_treatment import RiskTreatmentResponse

    expected = {
        RiskResponse: ["owner_name"],
        ControlResponse: ["owner_name"],
        EvidenceResponse: ["uploaded_by_name"],
        AuditResponse: ["auditor_name"],
        RiskTreatmentResponse: ["owner_name", "accepted_by_name"],
    }

    for schema, fields in expected.items():
        for field in fields:
            assert field in schema.model_fields, (
                f"{schema.__name__} is missing {field}"
            )
