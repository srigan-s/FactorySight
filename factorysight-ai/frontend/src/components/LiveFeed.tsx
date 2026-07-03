import { Pause, Play, RefreshCcw, Save } from "lucide-react";

type Props = {
  frame?: string | null;
  running: boolean;
  loading: boolean;
  onStart: () => void;
  onStop: () => void;
  onRefresh: () => void;
  onCapture: () => void;
};

export default function LiveFeed({ frame, running, loading, onStart, onStop, onRefresh, onCapture }: Props) {
  return (
    <section className="rounded-md border border-factory-line bg-white p-4 shadow-panel">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-factory-ink">Factory QA vision station</h2>
          <p className="text-sm text-slate-500">
            {running ? "Camera stream active" : "Place one workpiece in the inspection zone"}
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={running ? onStop : onStart}
            className="inline-flex h-10 items-center gap-2 rounded-md bg-factory-blue px-4 text-sm font-semibold text-white hover:bg-factory-navy"
          >
            {running ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
            {running ? "Stop" : "Start"}
          </button>
          <button
            type="button"
            onClick={onRefresh}
            disabled={loading}
            className="inline-flex h-10 items-center gap-2 rounded-md border border-factory-line bg-white px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-60"
          >
            <RefreshCcw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            Inspect
          </button>
          <button
            type="button"
            onClick={onCapture}
            disabled={loading || !running}
            className="inline-flex h-10 items-center gap-2 rounded-md border border-factory-line bg-white px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-60"
          >
            <Save className="h-4 w-4" />
            Save
          </button>
        </div>
      </div>

      <div className="aspect-video overflow-hidden rounded-md border border-slate-200 bg-slate-950">
        {frame ? (
          <img src={frame} alt="Processed webcam frame" className="h-full w-full object-contain" />
        ) : (
          <div className="grid h-full place-items-center text-center text-slate-400">
            <div>
              <div className="mx-auto mb-4 h-16 w-24 rounded border border-slate-700 bg-slate-900" />
              <p className="text-sm font-medium">No frame loaded</p>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
