"""Every surface must agree on what "Critical" means.

The dashboard card, the risk report and the GRC Intelligence overview each
counted critical risks with their own threshold. The dashboard and the report
used ``risk_score > 15``, so a risk scoring 16 was Critical there and High in
the Executive Intelligence panel on the same screen — the live dashboard read
"8 risks, 5 Critical" directly above "4 critical, 1 high".

The shared fixture organization is what makes this testable: its five risks
score 6, 10, 12, 16 and 20, so the two conventions give different answers
(1 critical under >= 20, 2 under > 15) and a regression cannot hide.
"""

import pytest

from app.core.risk_severity import (
    CRITICAL_RISK_SCORE,
    HIGH_RISK_SCORE,
    MEDIUM_RISK_SCORE,
    is_critical,
    is_high,
    risk_severity,
)
from app.services.dashboard_service import get_dashboard_data
from app.services.grc_intelligence_service import (
    get_grc_intelligence_overview,
)
from app.services.reports_service import get_risk_report


# ==========================================================
# THE BANDS THEMSELVES
# ==========================================================


def test_the_thresholds_are_the_agreed_ones():
    assert CRITICAL_RISK_SCORE == 20
    assert HIGH_RISK_SCORE == 15
    assert MEDIUM_RISK_SCORE == 8


@pytest.mark.parametrize(
    "score,expected",
    [
        (25, "Critical"),
        (20, "Critical"),
        (19, "High"),
        (16, "High"),
        (15, "High"),
        (14, "Medium"),
        (12, "Medium"),
        (8, "Medium"),
        (7, "Low"),
        (6, "Low"),
        (0, "Low"),
    ],
)
def test_risk_severity_bands(score, expected):
    assert risk_severity(score) == expected


def test_sixteen_is_high_not_critical():
    """The exact score that made the surfaces disagree."""

    assert is_high(16)
    assert not is_critical(16)
    assert is_critical(20)


def test_the_bands_do_not_overlap_or_leave_gaps():
    for score in range(0, 51):
        bands = [
            name
            for name, holds in (
                ("Critical", is_critical(score)),
                ("High", is_high(score)),
            )
            if holds
        ]

        # Critical and High must never both claim the same score; fixing the
        # critical threshold without moving the report's high band would have
        # left 16-19 in neither.
        assert len(bands) <= 1, f"{score} is in {bands}"

        assert risk_severity(score) in {
            "Critical",
            "High",
            "Medium",
            "Low",
        }


# ==========================================================
# THE SURFACES
# ==========================================================


def test_dashboard_counts_only_scores_at_or_above_twenty(
    db, users, resource_data
):
    dashboard = get_dashboard_data(db, users["admin"])

    # Five risks: 6, 10, 12, 16, 20. Only the 20 is Critical.
    assert dashboard["totalRisks"] == 5
    assert dashboard["criticalRisks"] == 1


def test_risk_report_agrees_with_the_dashboard(
    db, users, resource_data
):
    visible = [user.id for user in users.values()]

    report = get_risk_report(db, visible)
    dashboard = get_dashboard_data(db, users["admin"])

    assert (
        report["summary"]["critical_risks"]
        == dashboard["criticalRisks"]
    )

    # The report also bands High, which used to be 10..15 and so would have
    # dropped a score of 16 after the critical threshold moved to 20.
    assert report["summary"]["high_risks"] == 1


def test_grc_intelligence_overview_agrees_too(
    db, users, resource_data
):
    overview = get_grc_intelligence_overview(db, users["admin"])
    dashboard = get_dashboard_data(db, users["admin"])

    assert (
        overview.metrics.critical_risks
        == dashboard["criticalRisks"]
    )
    assert (
        overview.metrics.total_risks
        == dashboard["totalRisks"]
    )


def test_an_analyst_sees_their_high_risk_as_not_critical(
    db, users, resource_data
):
    """The analyst owns the score-16 risk and nothing else."""

    dashboard = get_dashboard_data(db, users["analyst"])

    assert dashboard["totalRisks"] == 1
    assert dashboard["criticalRisks"] == 0
