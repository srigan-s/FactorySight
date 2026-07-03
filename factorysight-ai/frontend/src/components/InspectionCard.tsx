import { AlertTriangle, CheckCircle2, CircleHelp, Timer } from "lucide-react";
import { Inspection, InspectionStatus } from "../types/inspection";

const statusStyles: Record<InspectionStatus, string> = {
  PASS: "bg-emerald-100 text-emerald-800 border-emerald-200",
  FAIL: "bg-red-100 text-red-800 border-red-200",
  REVIEW: "bg-amber-100 text-amber-800 border-amber-200",
};

const statusIcons: Record<InspectionStatus, JSX.Element> = {
  PASS: <CheckCircle2 className="h-5 w-5" />,
  FAIL: <AlertTriangle className="h-5 w-5" />,
  REVIEW: <CircleHelp className="h-5 w-5" />,
};

type Props = {
  inspection?: Inspection | null;
};

export default function InspectionCard({ inspection }: Props) {
  if (!inspection) {
    return (
      <section className="rounded-md border border-factory-line bg-white p-5 shadow-panel">
        <p className="text-sm font-medium text-slate-500">Awaiting inspection result</p>
        <div className="mt-4 grid grid-cols-2 gap-3 text-sm text-slate-500">
        <Metric label="Part width" value="--" />
        <Metric label="Part height" value="--" />
          <Metric label="Center X" value="--" />
          <Metric label="Center Y" value="--" />
        </div>
      </section>
    );
  }

  return (
    <section className="rounded-md border border-factory-line bg-white p-5 shadow-panel">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-slate-500">Current classification</p>
          <div
            className={`mt-2 inline-flex items-center gap-2 rounded-md border px-3 py-2 text-lg font-semibold ${statusStyles[inspection.status]}`}
          >
            {statusIcons[inspection.status]}
            {inspection.status}
          </div>
        </div>
        <div className="text-right text-sm text-slate-500">
          <div className="font-semibold text-slate-900">{Math.round(inspection.confidence * 100)}%</div>
          confidence
        </div>
      </div>

      <div className="mt-5 grid grid-cols-2 gap-3">
        <Metric label="Part width" value={formatMm(inspection.measurements.width_mm)} />
        <Metric label="Part height" value={formatMm(inspection.measurements.height_mm)} />
        <Metric label="Center X" value={formatPixel(inspection.measurements.centroid_x)} />
        <Metric label="Center Y" value={formatPixel(inspection.measurements.centroid_y)} />
      </div>

      <div className="mt-5 rounded-md bg-slate-50 p-3">
        <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-700">
          <Timer className="h-4 w-4" />
          Cycle time {inspection.cycle_time_sec.toFixed(3)}s
        </div>
        <div className="flex flex-wrap gap-2">
          {inspection.defects.length === 0 ? (
            <span className="rounded-md bg-emerald-50 px-2 py-1 text-xs font-medium text-emerald-700">
              checks passed
            </span>
          ) : (
            inspection.defects.map((defect) => (
              <span key={defect} className="rounded-md bg-slate-200 px-2 py-1 text-xs font-medium text-slate-700">
                {defect.replaceAll("_", " ")}
              </span>
            ))
          )}
        </div>
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-factory-line bg-white p-3">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-semibold text-factory-ink">{value}</p>
    </div>
  );
}

function formatMm(value: number | null) {
  return value === null ? "--" : `${value.toFixed(1)} mm`;
}

function formatPixel(value: number | null) {
  return value === null ? "--" : value.toString();
}
