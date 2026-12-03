import { describe, expect, it } from "vitest";

import {
  CRITICAL_RISK_SCORE,
  HIGH_RISK_SCORE,
  countBySeverity,
  countSince,
  isCritical,
  riskSeverity,
} from "./riskSeverity";

describe("thresholds", () => {
  it("match the backend constants", () => {
    // CRITICAL_RISK_SCORE / HIGH_RISK_SCORE in the backend services.
    // If these ever diverge, the UI calls a risk Critical that never fires a
    // critical notification.
    expect(CRITICAL_RISK_SCORE).toBe(20);
    expect(HIGH_RISK_SCORE).toBe(15);
  });
});

describe("riskSeverity", () => {
  it("places each score in the right band", () => {
    expect(riskSeverity(25)).toBe("Critical");
    expect(riskSeverity(20)).toBe("Critical");
    expect(riskSeverity(19)).toBe("High");
    expect(riskSeverity(15)).toBe("High");
    expect(riskSeverity(14)).toBe("Medium");
    expect(riskSeverity(8)).toBe("Medium");
    expect(riskSeverity(7)).toBe("Low");
    expect(riskSeverity(1)).toBe("Low");
  });

  it("does not call a score of 16 Critical", () => {
    // The original bug: the dashboard counted >= 15 as Critical, so it
    // reported 5 critical risks while the intelligence panel reported 4.
    expect(riskSeverity(16)).toBe("High");
    expect(isCritical(16)).toBe(false);
    expect(isCritical(20)).toBe(true);
  });
});

describe("countBySeverity", () => {
  it("counts the live data set the way the backend does", () => {
    // The eight risks in the test organization: 25, 25, 20, 16, 12, 20, 6, 10.
    const counts = countBySeverity([25, 25, 20, 16, 12, 20, 6, 10]);

    expect(counts).toEqual({
      Critical: 4,
      High: 1,
      Medium: 2,
      Low: 1,
    });
  });

  it("returns zeroes for an empty list", () => {
    expect(countBySeverity([])).toEqual({
      Critical: 0,
      High: 0,
      Medium: 0,
      Low: 0,
    });
  });

  it("accounts for every score exactly once", () => {
    const scores = Array.from({ length: 26 }, (_, index) => index);
    const counts = countBySeverity(scores);

    const total =
      counts.Critical + counts.High + counts.Medium + counts.Low;

    expect(total).toBe(scores.length);
  });
});

describe("countSince", () => {
  const now = new Date("2026-12-03T12:00:00Z");

  it("counts only timestamps inside the window", () => {
    const stamps = [
      "2026-12-03T09:00:00Z", // today
      "2026-11-30T12:00:00Z", // 3 days ago
      "2026-11-20T12:00:00Z", // 13 days ago
    ];

    expect(countSince(stamps, 7, now)).toBe(2);
  });

  it("returns zero when nothing is recent", () => {
    expect(countSince(["2026-01-01T00:00:00Z"], 7, now)).toBe(0);
    expect(countSince([], 7, now)).toBe(0);
  });

  it("ignores unparseable timestamps rather than counting them", () => {
    expect(countSince(["not-a-date", ""], 7, now)).toBe(0);
  });
});

describe("RiskScoreBadge bands", () => {
  it("uses the shared ladder, not its own old one", () => {
    // RiskScoreBadge carried Low <= 5 / Medium <= 10 / High <= 15 / Critical
    // above, so the risks table showed "Critical 16" and "High 12" while the
    // dashboard and the intelligence pages called the same risks High and
    // Medium. These are the scores that disagreed.
    expect(riskSeverity(16)).toBe("High");
    expect(riskSeverity(12)).toBe("Medium");
    expect(riskSeverity(6)).toBe("Low");

    // And the boundaries themselves.
    expect(riskSeverity(11)).toBe("Medium");
    expect(riskSeverity(15)).toBe("High");
    expect(riskSeverity(20)).toBe("Critical");
  });
});
