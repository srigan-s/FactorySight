import { Camera } from "lucide-react";
import { useEffect, useState } from "react";
import InspectionTable from "../components/InspectionTable";
import KPICards from "../components/KPICards";
import { getInspections, getKpis } from "../services/api";
import { Inspection, Kpis } from "../types/inspection";

type Props = {
  onOpenLive: () => void;
};

export default function Dashboard({ onOpenLive }: Props) {
  const [kpis, setKpis] = useState<Kpis | null>(null);
  const [inspections, setInspections] = useState<Inspection[]>([]);

  useEffect(() => {
    void Promise.all([getKpis(), getInspections({ limit: 8 })]).then(([kpiData, inspectionData]) => {
      setKpis(kpiData);
      setInspections(inspectionData);
    });
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 rounded-md border border-factory-line bg-white p-5 shadow-panel lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h2 className="text-xl font-semibold text-factory-ink">Martinrea FactorySight QA Cell</h2>
          <p className="mt-1 text-sm text-slate-500">
            Fast OpenCV inspection that checks part presence, size, shape profile, and material color cue.
          </p>
        </div>
        <button
          type="button"
          onClick={onOpenLive}
          className="inline-flex h-10 items-center gap-2 rounded-md bg-factory-blue px-4 text-sm font-semibold text-white hover:bg-factory-navy"
        >
          <Camera className="h-4 w-4" />
          Open live inspection
        </button>
      </div>

      <KPICards kpis={kpis} />

      <div className="grid gap-6 xl:grid-cols-[1fr_20rem]">
        <InspectionTable inspections={inspections} />
        <section className="rounded-md border border-factory-line bg-white p-5 shadow-panel">
          <h3 className="text-base font-semibold text-factory-ink">Result summary</h3>
          <div className="mt-4 space-y-3">
            <Bar label="PASS" value={kpis?.pass_count ?? 0} color="bg-emerald-500" total={kpis?.total_inspections ?? 0} />
            <Bar label="FAIL" value={kpis?.fail_count ?? 0} color="bg-red-500" total={kpis?.total_inspections ?? 0} />
            <Bar label="REVIEW" value={kpis?.review_count ?? 0} color="bg-amber-500" total={kpis?.total_inspections ?? 0} />
          </div>
        </section>
      </div>
    </div>
  );
}

function Bar({ label, value, total, color }: { label: string; value: number; total: number; color: string }) {
  const width = total ? `${Math.max(4, (value / total) * 100)}%` : "4%";
  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm">
        <span className="font-medium text-slate-700">{label}</span>
        <span className="text-slate-500">{value}</span>
      </div>
      <div className="h-2 rounded bg-slate-100">
        <div className={`h-2 rounded ${color}`} style={{ width }} />
      </div>
    </div>
  );
}
