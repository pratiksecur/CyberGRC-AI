import StatCard from "./StatCard";

import {
  ShieldAlert,
  ShieldCheck,
  TriangleAlert,
  BarChart3,
} from "lucide-react";

import type { Risk } from "@/api/risks";

import {
  CRITICAL_RISK_SCORE,
  countSince,
  isCritical,
} from "@/lib/riskSeverity";

interface Props {
  risks: Risk[];
}

export default function RiskOverview({
  risks,
}: Props) {

  const total = risks.length;

  const open = risks.filter(
    (risk) => risk.status === "Open"
  ).length;

  const critical = risks.filter(
    (risk) => isCritical(risk.risk_score)
  ).length;

  const average =
    total > 0
      ? (
          risks.reduce(
            (sum, risk) => sum + risk.risk_score,
            0
          ) / total
        ).toFixed(1)
      : "0";

  // The only movement this data can actually support: risks whose created_at
  // falls in the last seven days. How many risks were opened or closed today,
  // or how the average score moved, would need history the API does not keep,
  // so those cards show no trend rather than an invented one.
  const addedThisWeek = countSince(
    risks.map((risk) => risk.created_at),
    7
  );

  return (

    <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">

        <StatCard
            title="Total Risks"
            value={total}
            subtitle="All registered risks"
            trend={
              addedThisWeek > 0
                ? `+${addedThisWeek} this week`
                : undefined
            }
            trendPositive={false}
            icon={ShieldCheck}
            iconColor="bg-blue-600"
        />

        <StatCard
            title="Open Risks"
            value={open}
            subtitle="Require attention"
            icon={ShieldAlert}
            iconColor="bg-amber-500"
        />

        <StatCard
            title="Critical Risks"
            value={critical}
            subtitle={`Score ≥ ${CRITICAL_RISK_SCORE}`}
            icon={TriangleAlert}
            iconColor="bg-red-600"
        />

        <StatCard
            title="Average Score"
            value={average}
            subtitle="Overall risk level"
            icon={BarChart3}
            iconColor="bg-emerald-600"
        />

    </div>

  );

}
