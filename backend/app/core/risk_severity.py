"""One definition of risk severity for the whole backend.

Several services grew their own copy of this ladder, and the copies drifted.
The majority — executive_intelligence_service, control_intelligence_service,
ai_grc_analyst_service, regulatory_intelligence_service,
continuous_risk_state_service, notification_events and
executive_dashboard_ai_service — settled on:

    Critical >= 20
    High     >= 15
    Medium   >= 8
    Low       < 8

but dashboard_service, reports_service and grc_intelligence_service kept the
older ``risk_score > 15`` rule, which makes anything from 16 up "Critical".
A risk scoring 16 was therefore counted as Critical on the dashboard card and
in the risk report while the Executive Intelligence panel on the very same
screen counted it as High — "8 risks, 5 Critical" above "4 critical, 1 high".

The frontend has the same constants in ``src/lib/riskSeverity.ts``. Change
both together, and remember that the backend decides when a risk is critical
for notifications: a lower threshold anywhere else labels a risk Critical
that never fires a critical alert.

Monitoring is deliberately different. ``grc_monitoring_service`` compares
against ``EnterpriseConfiguration.default_risk_threshold`` so a tenant can
tune when monitoring alerts fire. That is a configurable alert threshold, not
a severity band, and it is not expected to match these values.
"""

CRITICAL_RISK_SCORE = 20
HIGH_RISK_SCORE = 15
MEDIUM_RISK_SCORE = 8


def is_critical(score: int) -> bool:
    """Whether a risk score falls in the Critical band."""

    return score >= CRITICAL_RISK_SCORE


def is_high(score: int) -> bool:
    """Whether a risk score falls in the High band (and not Critical)."""

    return HIGH_RISK_SCORE <= score < CRITICAL_RISK_SCORE


def is_medium(score: int) -> bool:
    """Whether a risk score falls in the Medium band."""

    return MEDIUM_RISK_SCORE <= score < HIGH_RISK_SCORE


def risk_severity(score: int) -> str:
    """The band name for a risk score: Critical, High, Medium or Low."""

    if score >= CRITICAL_RISK_SCORE:
        return "Critical"

    if score >= HIGH_RISK_SCORE:
        return "High"

    if score >= MEDIUM_RISK_SCORE:
        return "Medium"

    return "Low"
