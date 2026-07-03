import {
  ArrowRight,
  Boxes,
  Camera,
  CheckCircle2,
  Cpu,
  Database,
  Gauge,
  GitBranch,
  Layers3,
  ScanSearch,
  Server,
} from "lucide-react";
import martinreaLogo from "../assets/martinrea.png";

type Props = {
  onOpenDashboard: () => void;
};

const pipeline = [
  {
    title: "Capture",
    text: "OpenCV reads a webcam frame or uploaded sample image from the inspection station.",
    icon: Camera,
  },
  {
    title: "Segment",
    text: "Python converts the image to HSV and grayscale, then builds a fast foreground mask.",
    icon: ScanSearch,
  },
  {
    title: "Measure",
    text: "Contours provide bounding boxes, center points, fill ratio, shape profile, and color cue.",
    icon: Gauge,
  },
  {
    title: "Decide",
    text: "Rule-based QA logic returns PASS, FAIL, or REVIEW and stores the result in SQLite.",
    icon: CheckCircle2,
  },
];

const techStack = [
  ["Python", "Coordinates the backend inspection pipeline."],
  ["OpenCV", "Handles camera frames, masks, contours, drawing, and image encoding."],
  ["FastAPI", "Serves inspection, webcam, KPI, history, and config endpoints."],
  ["SQLite", "Persists inspection records and dashboard metrics locally."],
  ["React + TypeScript", "Renders the live station, dashboard, history, and settings UI."],
  ["TailwindCSS", "Provides the responsive industrial interface styling."],
];

const decisions = [
  ["PASS", "One clear workpiece is isolated and within the inspectable size range."],
  ["FAIL", "The part is undersized, too far, oversized, or too close for reliable QA."],
  ["REVIEW", "No part, multiple parts, or a partial part needs operator attention."],
];

export default function Intro({ onOpenDashboard }: Props) {
  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-md border border-factory-line bg-white shadow-panel">
        <div className="grid min-h-[520px] lg:grid-cols-[1.05fr_0.95fr]">
          <div className="flex flex-col justify-between p-6 sm:p-8 lg:p-10">
            <div>
              <div className="mb-8 flex items-center gap-4">
                <img src={martinreaLogo} alt="Martinrea logo" className="h-16 w-16 rounded-md object-contain" />
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.28em] text-factory-blue">
                    Martinrea FactorySight QA
                  </p>
                  <h2 className="mt-1 text-3xl font-semibold tracking-normal text-factory-ink sm:text-4xl">
                    Vision inspection for the factory floor
                  </h2>
                </div>
              </div>

              <p className="max-w-2xl text-base leading-7 text-slate-600">
                A real-time QA station that uses Python and OpenCV to inspect a workpiece, classify the result, and
                log production-quality data for review. The demo is intentionally explainable: fast computer vision
                rules first, with a clean path to machine-learning defect detection later.
              </p>

              <div className="mt-8 grid gap-3 sm:grid-cols-3">
                <Stat label="Cycle target" value="< 50 ms" />
                <Stat label="Decision states" value="3" />
                <Stat label="Data store" value="SQLite" />
              </div>
            </div>

            <div className="mt-8 flex flex-wrap gap-3">
              <button
                type="button"
                onClick={onOpenDashboard}
                className="inline-flex h-11 items-center gap-2 rounded-md bg-factory-blue px-5 text-sm font-semibold text-white shadow-sm transition hover:bg-factory-navy"
              >
                Start Here
                <ArrowRight className="h-4 w-4" />
              </button>
              <button
                type="button"
                onClick={onOpenDashboard}
                className="inline-flex h-11 items-center gap-2 rounded-md border border-factory-line bg-white px-5 text-sm font-semibold text-factory-ink transition hover:border-factory-blue hover:text-factory-blue"
              >
                View Dashboard
              </button>
            </div>
          </div>

          <div className="relative flex min-h-[360px] items-center justify-center bg-factory-navy p-8 text-white">
            <div className="absolute inset-0 opacity-20">
              <div
                className="h-full w-full"
                style={{
                  backgroundImage:
                    "linear-gradient(135deg, rgba(255,255,255,0.18) 0, rgba(255,255,255,0) 34%), linear-gradient(90deg, rgba(255,255,255,0.10) 1px, transparent 1px), linear-gradient(0deg, rgba(255,255,255,0.10) 1px, transparent 1px)",
                  backgroundSize: "auto, 44px 44px, 44px 44px",
                }}
              />
            </div>
            <div className="relative w-full max-w-md">
              <div className="mb-5 flex items-center justify-between border-b border-white/20 pb-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.22em] text-slate-300">Inspection logic</p>
                  <p className="mt-1 text-2xl font-semibold">Edge QA pipeline</p>
                </div>
                <Cpu className="h-9 w-9 text-factory-cyan" />
              </div>
              <div className="space-y-3">
                {pipeline.map((step, index) => {
                  const Icon = step.icon;
                  return (
                    <div key={step.title} className="grid grid-cols-[2.5rem_1fr] gap-3 rounded-md border border-white/15 bg-white/10 p-4">
                      <div className="grid h-10 w-10 place-items-center rounded-md bg-white text-factory-blue">
                        <Icon className="h-5 w-5" />
                      </div>
                      <div>
                        <p className="text-sm font-semibold">
                          {index + 1}. {step.title}
                        </p>
                        <p className="mt-1 text-sm leading-6 text-slate-300">{step.text}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="grid gap-6 xl:grid-cols-[1fr_24rem]">
        <div className="rounded-md border border-factory-line bg-white p-5 shadow-panel sm:p-6">
          <div className="mb-5 flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-md bg-factory-blue text-white">
              <GitBranch className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-factory-ink">How The QA Decision Works</h3>
              <p className="text-sm text-slate-500">Clear rules that are easy to defend in an interview.</p>
            </div>
          </div>
          <div className="grid gap-3 md:grid-cols-3">
            {decisions.map(([status, text]) => (
              <div key={status} className="rounded-md border border-factory-line bg-slate-50 p-4">
                <p className="text-sm font-semibold text-factory-blue">{status}</p>
                <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-md border border-factory-line bg-white p-5 shadow-panel sm:p-6">
          <div className="mb-4 flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-md bg-slate-100 text-factory-blue">
              <Boxes className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-factory-ink">Factory Fit</h3>
              <p className="text-sm text-slate-500">Built around controlled inspection cells.</p>
            </div>
          </div>
          <div className="space-y-3 text-sm leading-6 text-slate-600">
            <p>Works best with a fixed camera, a consistent light background, and one part presented at a time.</p>
            <p>That mirrors many production QA fixtures, where speed and explainability matter before model complexity.</p>
          </div>
        </div>
      </section>

      <section className="rounded-md border border-factory-line bg-white p-5 shadow-panel sm:p-6">
        <div className="mb-5 flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-md bg-factory-blue text-white">
            <Layers3 className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-factory-ink">Technology Breakdown</h3>
            <p className="text-sm text-slate-500">What each library contributes to the full-stack demo.</p>
          </div>
        </div>
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {techStack.map(([name, text]) => (
            <div key={name} className="rounded-md border border-factory-line p-4">
              <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-factory-ink">
                {name === "SQLite" ? <Database className="h-4 w-4 text-factory-blue" /> : <Server className="h-4 w-4 text-factory-blue" />}
                {name}
              </div>
              <p className="text-sm leading-6 text-slate-600">{text}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-factory-line bg-slate-50 p-4">
      <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">{label}</p>
      <p className="mt-2 text-2xl font-semibold text-factory-ink">{value}</p>
    </div>
  );
}
