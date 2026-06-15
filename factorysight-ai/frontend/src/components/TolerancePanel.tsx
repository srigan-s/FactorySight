import { Save } from "lucide-react";
import { useEffect, useState } from "react";
import { Tolerances } from "../types/inspection";

type Props = {
  tolerances: Tolerances;
  saving: boolean;
  onSave: (values: Tolerances) => void;
};

const fields: Array<{ key: keyof Tolerances; label: string; step: number }> = [
  { key: "expected_width_mm", label: "Expected width mm", step: 0.1 },
  { key: "expected_height_mm", label: "Expected height mm", step: 0.1 },
  { key: "width_tolerance_mm", label: "Width tolerance mm", step: 0.1 },
  { key: "height_tolerance_mm", label: "Height tolerance mm", step: 0.1 },
  { key: "required_hole_count", label: "Required holes", step: 1 },
  { key: "max_rotation_deg", label: "Max rotation deg", step: 0.1 },
  { key: "pixel_to_mm", label: "Pixel to mm", step: 0.01 },
];

export default function TolerancePanel({ tolerances, saving, onSave }: Props) {
  const [draft, setDraft] = useState<Tolerances>(tolerances);

  useEffect(() => {
    setDraft(tolerances);
  }, [tolerances]);

  return (
    <form
      className="rounded-md border border-factory-line bg-white p-5 shadow-panel"
      onSubmit={(event) => {
        event.preventDefault();
        onSave({
          ...draft,
          required_hole_count: Math.round(draft.required_hole_count),
        });
      }}
    >
      <div className="grid gap-4 md:grid-cols-2">
        {fields.map((field) => (
          <label key={field.key} className="block">
            <span className="text-sm font-medium text-slate-700">{field.label}</span>
            <input
              type="number"
              step={field.step}
              min={field.key === "required_hole_count" ? 0 : 0.01}
              value={draft[field.key]}
              onChange={(event) =>
                setDraft((current) => ({
                  ...current,
                  [field.key]: Number(event.target.value),
                }))
              }
              className="mt-2 h-11 w-full rounded-md border border-factory-line px-3 text-sm outline-none focus:border-factory-cyan focus:ring-2 focus:ring-cyan-100"
            />
          </label>
        ))}
      </div>
      <button
        type="submit"
        disabled={saving}
        className="mt-5 inline-flex h-10 items-center gap-2 rounded-md bg-factory-ink px-4 text-sm font-semibold text-white hover:bg-slate-700 disabled:opacity-60"
      >
        <Save className="h-4 w-4" />
        {saving ? "Saving" : "Save tolerances"}
      </button>
    </form>
  );
}
