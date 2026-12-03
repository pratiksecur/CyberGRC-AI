/*
 * One definition of risk severity for the whole front end.
 *
 * These thresholds mirror CRITICAL_RISK_SCORE and HIGH_RISK_SCORE in the
 * backend services (executive_intelligence_service, control_intelligence_service,
 * ai_grc_analyst_service, regulatory_intelligence_service, notification_events).
 *
 * Keep them in step with the backend. The backend decides when a risk is
 * critical for notifications and executive intelligence, so a lower threshold
 * here would label a risk "Critical" in the UI that never triggers a critical
 * alert — which is how the dashboard came to report 5 critical risks while the
 * intelligence panel reported 4 on the same screen.
 */

export const CRITICAL_RISK_SCORE = 20;
export const HIGH_RISK_SCORE = 15;
export const MEDIUM_RISK_SCORE = 8;

export type RiskSeverity = "Critical" | "High" | "Medium" | "Low";

export function riskSeverity(score: number): RiskSeverity {
  if (score >= CRITICAL_RISK_SCORE) return "Critical";
  if (score >= HIGH_RISK_SCORE) return "High";
  if (score >= MEDIUM_RISK_SCORE) return "Medium";
  return "Low";
}

export function isCritical(score: number): boolean {
  return score >= CRITICAL_RISK_SCORE;
}

/** Count how many of each severity, in the order used by the charts. */
export function countBySeverity(
  scores: number[]
): Record<RiskSeverity, number> {
  const counts: Record<RiskSeverity, number> = {
    Low: 0,
    Medium: 0,
    High: 0,
    Critical: 0,
  };

  for (const score of scores) {
    counts[riskSeverity(score)] += 1;
  }

  return counts;
}

/**
 * How many of these timestamps fall within the last `days` days.
 *
 * Used for the dashboard's "new this week" figure. Anything the data cannot
 * answer — how many risks were opened or closed today, how the average score
 * moved — is not shown at all rather than guessed at.
 */
export function countSince(
  timestamps: string[],
  days: number,
  now: Date = new Date()
): number {
  const cutoff = now.getTime() - days * 24 * 60 * 60 * 1000;

  return timestamps.filter((value) => {
    const time = new Date(value).getTime();

    return Number.isFinite(time) && time >= cutoff;
  }).length;
}
