import { useEffect, useState } from "react";
import TolerancePanel from "../components/TolerancePanel";
import { getTolerances, saveTolerances } from "../services/api";
import { Tolerances } from "../types/inspection";

export default function Settings() {
  const [tolerances, setTolerances] = useState<Tolerances | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    void getTolerances().then(setTolerances);
  }, []);

  const handleSave = async (values: Tolerances) => {
    setSaving(true);
    setSaved(false);
    try {
      const updated = await saveTolerances(values);
      setTolerances(updated);
      setSaved(true);
    } finally {
      setSaving(false);
    }
  };

  if (!tolerances) {
    return <div className="rounded-md border border-factory-line bg-white p-5 shadow-panel">Loading tolerances...</div>;
  }

  return (
    <div className="max-w-4xl space-y-4">
      <div className="rounded-md border border-factory-line bg-white p-5 shadow-panel">
        <h2 className="text-lg font-semibold text-factory-ink">Inspection tolerance configuration</h2>
        <p className="mt-1 text-sm text-slate-500">
          These values drive the width, height, hole-count, rotation, and pixel-to-mm checks in the OpenCV pipeline.
        </p>
      </div>
      <TolerancePanel tolerances={tolerances} saving={saving} onSave={handleSave} />
      {saved && (
        <div className="rounded-md border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800">
          Tolerances saved.
        </div>
      )}
    </div>
  );
}
