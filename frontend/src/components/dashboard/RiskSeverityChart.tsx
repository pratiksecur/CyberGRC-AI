import type { Risk } from "@/api/risks";

import { countBySeverity } from "@/lib/riskSeverity";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

interface Props {
  risks: Risk[];
}

export default function RiskSeverityChart({
  risks,
}: Props) {

  // Severity bands come from lib/riskSeverity so this chart, the badges on
  // every risk page and the backend all agree on what "Critical" means.
  const counts = countBySeverity(
    risks.map((risk) => risk.risk_score)
  );

  const data = [
    { name: "Low", value: counts.Low },
    { name: "Medium", value: counts.Medium },
    { name: "High", value: counts.High },
    { name: "Critical", value: counts.Critical },
  ];

  return (

    <div className="rounded-2xl border bg-white p-6 shadow-sm">

      <h2 className="mb-6 text-lg font-semibold">
        Risk Severity Distribution
      </h2>

      <div className="h-80">

        <ResponsiveContainer
          width="100%"
          height="100%"
        >

          <BarChart data={data}>

            <CartesianGrid strokeDasharray="3 3" />

            <XAxis dataKey="name" />

            <YAxis />

            <Tooltip />

            <Bar
                dataKey="value"
                fill="#2563eb"
                radius={[8, 8, 0, 0]}
            />

          </BarChart>

        </ResponsiveContainer>

      </div>

    </div>

  );

}