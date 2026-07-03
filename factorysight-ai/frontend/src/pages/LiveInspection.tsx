import { Upload } from "lucide-react";
import { ChangeEvent, useEffect, useRef, useState } from "react";
import InspectionCard from "../components/InspectionCard";
import LiveFeed from "../components/LiveFeed";
import {
  getDemoSamples,
  getFrame,
  inspectDemoSample,
  inspectImage,
  startWebcam,
  stopWebcam,
} from "../services/api";
import { DemoSample, Inspection } from "../types/inspection";

export default function LiveInspection() {
  const [frame, setFrame] = useState<string | null>(null);
  const [inspection, setInspection] = useState<Inspection | null>(null);
  const [running, setRunning] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [demoSamples, setDemoSamples] = useState<DemoSample[]>([]);
  const timerRef = useRef<number | null>(null);
  const requestInFlightRef = useRef(false);

  const loadFrame = async (log = false) => {
    if (requestInFlightRef.current) {
      return;
    }
    requestInFlightRef.current = true;
    setLoading(true);
    setError(null);
    try {
      const data = await getFrame({ log });
      setFrame(data.frame);
      setInspection(data.inspection);
      setRunning(data.running);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load camera frame");
    } finally {
      requestInFlightRef.current = false;
      setLoading(false);
    }
  };

  const handleStart = async () => {
    setError(null);
    try {
      await startWebcam();
      setRunning(true);
      await loadFrame(false);
    } catch (err) {
      setRunning(false);
      setError(err instanceof Error ? err.message : "Unable to start webcam");
    }
  };

  const handleStop = async () => {
    await stopWebcam();
    setRunning(false);
    if (timerRef.current) {
      window.clearInterval(timerRef.current);
    }
  };

  const handleUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await inspectImage(file);
      setFrame(data.frame);
      setInspection(data.inspection);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to inspect image");
    } finally {
      setLoading(false);
      event.target.value = "";
    }
  };

  const handleDemo = async (sample: DemoSample) => {
    setLoading(true);
    setError(null);
    try {
      const data = await inspectDemoSample(sample.id);
      setFrame(data.frame);
      setInspection(data.inspection);
      setRunning(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to inspect demo sample");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    getDemoSamples()
      .then(setDemoSamples)
      .catch(() => setDemoSamples([]));
  }, []);

  useEffect(() => {
    if (running) {
      timerRef.current = window.setInterval(() => {
        void loadFrame(false);
      }, 250);
    }
    return () => {
      if (timerRef.current) {
        window.clearInterval(timerRef.current);
      }
    };
  }, [running]);

  return (
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_24rem]">
      <div className="space-y-5">
        <LiveFeed
          frame={frame}
          running={running}
          loading={loading}
          onStart={handleStart}
          onStop={handleStop}
          onRefresh={() => loadFrame(false)}
          onCapture={() => loadFrame(true)}
        />
        {error && (
          <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-800">
            {error}
          </div>
        )}
        <section className="rounded-md border border-factory-line bg-white p-4 shadow-panel">
          <label className="inline-flex h-10 cursor-pointer items-center gap-2 rounded-md border border-factory-line px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50">
            <Upload className="h-4 w-4" />
            Inspect sample image
            <input type="file" accept="image/*" className="hidden" onChange={handleUpload} />
          </label>
        </section>
        <section className="rounded-md border border-factory-line bg-white p-4 shadow-panel">
          <div className="mb-3">
            <h2 className="text-base font-semibold text-factory-ink">Demo part queue</h2>
            <p className="text-sm text-slate-500">Click through simulated workpieces that show pass, fail, and review outcomes.</p>
          </div>
          <div className="grid gap-3 md:grid-cols-2">
            {demoSamples.map((sample) => (
              <button
                key={sample.id}
                type="button"
                onClick={() => handleDemo(sample)}
                className="rounded-md border border-factory-line p-3 text-left hover:border-factory-cyan hover:bg-slate-50"
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="font-semibold text-slate-900">{sample.label}</p>
                    <p className="mt-1 text-sm text-slate-500">{sample.description}</p>
                  </div>
                  <span
                    className={`rounded-md px-2 py-1 text-xs font-semibold ${
                      sample.expected_status === "PASS"
                        ? "bg-emerald-100 text-emerald-800"
                        : sample.expected_status === "REVIEW"
                          ? "bg-amber-100 text-amber-800"
                          : "bg-red-100 text-red-800"
                    }`}
                  >
                    {sample.expected_status}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </section>
      </div>
      <InspectionCard inspection={inspection} />
    </div>
  );
}
