import { riskSeverity, type RiskSeverity } from "@/lib/riskSeverity";

/*
 * The severity badge shown beside a risk score.
 *
 * This file used to carry its own threshold ladder (Low <= 5, Medium <= 10,
 * High <= 15, Critical above that), which is the pre-2026 convention. Every
 * other part of the app — the backend services, the intelligence pages and
 * the dashboard — settled on Critical >= 20, High >= 15, Medium >= 8, so this
 * badge labelled a score of 16 "Critical" and a score of 12 "High" while the
 * same risk counted as High and Medium everywhere else. It now derives the
 * band from the shared helper and only decides the colours.
 */

const BADGE_CLASSES: Record<RiskSeverity, string> = {
  Low: "bg-green-100 text-green-700",
  Medium: "bg-yellow-100 text-yellow-700",
  High: "bg-orange-100 text-orange-700",
  Critical: "bg-red-100 text-red-700",
};

interface Props {
  score: number;
}

export default function RiskScoreBadge({ score }: Props) {
  const label = riskSeverity(score);

  return (
    <div className="flex flex-col gap-1">

      <span
        className={`inline-flex w-fit rounded-full px-3 py-1 text-xs font-semibold ${BADGE_CLASSES[label]}`}
      >
        {label}
      </span>

      <span className="font-semibold text-slate-800">
        {score}
      </span>

    </div>
  );
}
