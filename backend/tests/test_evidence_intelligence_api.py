"""The Evidence Intelligence endpoint over HTTP.

The service functions behind this endpoint are covered in
test_phase62_evidence_intelligence.py, but nothing exercised the route
itself. A name used in the route body but missing from its imports raises
NameError only when the route runs, so the endpoint returned 500 for every
caller while the whole suite stayed green. These tests call it over HTTP so
that cannot happen again.
"""

import pytest

ENDPOINT = "/api/v1/evidence/intelligence"

COVERAGE_FIELDS = {
    "total_controls",
    "controls_with_evidence",
    "controls_without_evidence",
    "coverage_percent",
    "total_evidence",
    "fresh_evidence",
    "aging_evidence",
    "stale_evidence",
    "risk_mapped_evidence",
    "average_quality_score",
    "average_completeness_score",
    "audit_readiness_score",
    "audit_ready",
}


def test_endpoint_returns_a_complete_report(
    client, auth_headers, users, resource_data
):
    response = client.get(ENDPOINT, headers=auth_headers(users["admin"]))

    assert response.status_code == 200, response.text

    body = response.json()

    assert COVERAGE_FIELDS <= set(body["coverage"])
    assert isinstance(body["evidence"], list)
    assert isinstance(body["missing_evidence"], list)
    assert isinstance(body["collection_workflows"], list)
    assert isinstance(body["audit_package_evidence_ids"], list)


def test_every_evidence_item_is_fully_populated(
    client, auth_headers, users, resource_data
):
    """Each item must serialise, so every nested schema name resolves."""

    body = client.get(
        ENDPOINT, headers=auth_headers(users["admin"])
    ).json()

    assert body["evidence"], "the fixture organization should have evidence"

    for item in body["evidence"]:
        assert item["evidence_id"]
        assert item["control_id"]
        assert item["freshness"]
        assert item["completeness"]
        assert item["quality"]


def test_coverage_counts_agree_with_each_other(
    client, auth_headers, users, resource_data
):
    coverage = client.get(
        ENDPOINT, headers=auth_headers(users["admin"])
    ).json()["coverage"]

    assert (
        coverage["controls_with_evidence"]
        + coverage["controls_without_evidence"]
        == coverage["total_controls"]
    )

    assert (
        coverage["fresh_evidence"]
        + coverage["aging_evidence"]
        + coverage["stale_evidence"]
        == coverage["total_evidence"]
    )

    assert 0 <= coverage["coverage_percent"] <= 100
    assert 0 <= coverage["audit_readiness_score"] <= 100


def test_endpoint_requires_login(client):
    assert client.get(ENDPOINT).status_code == 401


@pytest.mark.parametrize(
    "role", ["admin", "manager", "analyst", "auditor", "employee"]
)
def test_every_role_that_may_view_evidence_gets_a_report(
    client, auth_headers, users, resource_data, role
):
    response = client.get(ENDPOINT, headers=auth_headers(users[role]))

    assert response.status_code == 200, response.text
    assert COVERAGE_FIELDS <= set(response.json()["coverage"])


def test_one_organization_cannot_see_anothers_evidence(
    client, auth_headers, users, resource_data, second_organization
):
    body = client.get(
        ENDPOINT,
        headers=auth_headers(second_organization["user"]),
    ).json()

    assert body["evidence"] == []
    assert body["coverage"]["total_evidence"] == 0
