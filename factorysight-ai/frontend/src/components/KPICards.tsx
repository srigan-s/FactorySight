import { Activity, AlertTriangle, BadgeCheck, Gauge, SearchCheck, Timer } from "lucide-react";
import { Kpis } from "../types/inspection";

type Props = {
  kpis?: Kpis | null;
};

export default function KPICards({ kpis }: Props) {
  const cards = [
    {
      label: "Total inspections",
      value: kpis?.total_inspections ?? 0,
      icon: SearchCheck,
      accent: "text-factory-blue",
    },
    {
      label: "Pass rate",
      value: `${kpis?.pass_rate ?? 0}%`,
      icon: BadgeCheck,
      accent: "text-emerald-600",
    },
    {
      label: "Reject rate",
      value: `${kpis?.defect_rate ?? 0}%`,
      icon: AlertTriangle,
      accent: "text-red-600",
    },
    {
      label: "Avg cycle",
      value: `${kpis?.average_cycle_time_sec ?? 0}s`,
      icon: Timer,
      accent: "text-slate-700",
    },
    {
      label: "Review queue",
      value: kpis?.review_count ?? 0,
      icon: Activity,
      accent: "text-amber-600",
    },
    {
      label: "Top check",
      value: kpis?.most_common_defect?.replaceAll("_", " ") ?? "none",
      icon: Gauge,
      accent: "text-factory-blue",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <section key={card.label} className="rounded-md border border-factory-line bg-white p-5 shadow-panel transition hover:border-factory-blue/40">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-slate-500">{card.label}</p>
                <p className="mt-2 max-w-[12rem] truncate text-2xl font-semibold text-factory-ink">{card.value}</p>
              </div>
              <Icon className={`h-7 w-7 ${card.accent}`} />
            </div>
          </section>
        );
      })}
    </div>
  );
}
