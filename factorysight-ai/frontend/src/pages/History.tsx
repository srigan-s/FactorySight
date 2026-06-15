import { RefreshCcw } from "lucide-react";
import { useEffect, useState } from "react";
import InspectionTable from "../components/InspectionTable";
import { getInspections } from "../services/api";
import { Inspection, InspectionStatus } from "../types/inspection";

type Filter = "ALL" | InspectionStatus;

const filters: Filter[] = ["ALL", "PASS", "FAIL", "REVIEW"];

export default function History() {
  const [filter, setFilter] = useState<Filter>("ALL");
  const [inspections, setInspections] = useState<Inspection[]>([]);
  const [loading, setLoading] = useState(false);

  const load = () => {
    setLoading(true);
    getInspections({ status: filter === "ALL" ? undefined : filter, limit: 300 })
      .then(setInspections)
      .finally(() => setLoading(false));
  };

  useEffect(load, [filter]);

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 rounded-md border border-factory-line bg-white p-4 shadow-panel md:flex-row md:items-center md:justify-between">
        <div className="flex flex-wrap gap-2">
          {filters.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setFilter(item)}
              className={`h-9 rounded-md px-3 text-sm font-semibold ${
                filter === item ? "bg-factory-ink text-white" : "border border-factory-line bg-white text-slate-700"
              }`}
            >
              {item}
            </button>
          ))}
        </div>
        <button
          type="button"
          onClick={load}
          className="inline-flex h-9 items-center gap-2 rounded-md border border-factory-line px-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
        >
          <RefreshCcw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>
      <InspectionTable inspections={inspections} />
    </div>
  );
}
