import { Inspection, InspectionStatus } from "../types/inspection";

const statusStyles: Record<InspectionStatus, string> = {
  PASS: "bg-emerald-100 text-emerald-800",
  FAIL: "bg-red-100 text-red-800",
  REVIEW: "bg-amber-100 text-amber-800",
};

type Props = {
  inspections: Inspection[];
};

export default function InspectionTable({ inspections }: Props) {
  return (
    <div className="overflow-hidden rounded-md border border-factory-line bg-white shadow-panel">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-factory-line text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Time</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Part</th>
              <th className="px-4 py-3">Checks</th>
              <th className="px-4 py-3 text-right">Cycle</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-factory-line">
            {inspections.map((inspection) => (
              <tr key={inspection.id} className="hover:bg-slate-50">
                <td className="whitespace-nowrap px-4 py-3 text-slate-700">
                  {new Date(inspection.timestamp).toLocaleString()}
                </td>
                <td className="px-4 py-3">
                  <span
                    className={`inline-flex rounded-md px-2 py-1 text-xs font-semibold ${statusStyles[inspection.status]}`}
                  >
                    {inspection.status}
                  </span>
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-slate-600">
                  W {formatNumber(inspection.measurements.width_mm)} / H{" "}
                  {formatNumber(inspection.measurements.height_mm)} / center{" "}
                  {inspection.measurements.centroid_x ?? "--"}, {inspection.measurements.centroid_y ?? "--"}
                </td>
                <td className="px-4 py-3 text-slate-600">
                  {inspection.defects.length ? inspection.defects.join(", ").replaceAll("_", " ") : "none"}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-right font-medium text-slate-800">
                  {inspection.cycle_time_sec.toFixed(3)}s
                </td>
              </tr>
            ))}
            {inspections.length === 0 && (
              <tr>
                <td className="px-4 py-8 text-center text-slate-500" colSpan={5}>
                  No inspections found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function formatNumber(value: number | null) {
  return value === null ? "--" : value.toFixed(1);
}
