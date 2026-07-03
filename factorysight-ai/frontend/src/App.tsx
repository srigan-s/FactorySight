import { useState } from "react";
import Sidebar, { AppPage } from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import History from "./pages/History";
import Intro from "./pages/Intro";
import LiveInspection from "./pages/LiveInspection";
import Settings from "./pages/Settings";

const pageTitles: Record<AppPage, string> = {
  intro: "Martinrea FactorySight QA",
  dashboard: "Dashboard",
  live: "Live Inspection",
  history: "Inspection History",
  settings: "Settings",
};

const mobileNav: Array<{ id: AppPage; label: string }> = [
  { id: "intro", label: "Overview" },
  { id: "dashboard", label: "Dashboard" },
  { id: "live", label: "Live" },
  { id: "history", label: "History" },
  { id: "settings", label: "Settings" },
];

export default function App() {
  const [page, setPage] = useState<AppPage>("intro");

  return (
    <div className="min-h-screen bg-[#eef1f4] text-slate-900">
      <div className="flex min-h-screen">
        <Sidebar currentPage={page} onNavigate={setPage} />
        <main className="flex-1 overflow-x-hidden">
          <header className="border-b border-factory-line bg-white/95 px-5 py-4 sm:px-8">
            <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-factory-blue">
                  Martinrea FactorySight QA
                </p>
                <h1 className="text-2xl font-semibold text-factory-ink">{pageTitles[page]}</h1>
              </div>
              <div className="text-sm text-slate-500">Automotive quality inspection station</div>
            </div>
            <nav className="mt-4 flex gap-2 overflow-x-auto md:hidden">
              {mobileNav.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setPage(item.id)}
                  className={`h-9 shrink-0 rounded-md px-3 text-sm font-semibold ${
                    page === item.id ? "bg-factory-blue text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </nav>
          </header>
          <section className="p-5 sm:p-8">
            {page === "intro" && <Intro onOpenDashboard={() => setPage("dashboard")} />}
            {page === "dashboard" && <Dashboard onOpenLive={() => setPage("live")} />}
            {page === "live" && <LiveInspection />}
            {page === "history" && <History />}
            {page === "settings" && <Settings />}
          </section>
        </main>
      </div>
    </div>
  );
}
