import { useState } from "react";
import Sidebar, { AppPage } from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import History from "./pages/History";
import LiveInspection from "./pages/LiveInspection";
import Settings from "./pages/Settings";

const pageTitles: Record<AppPage, string> = {
  dashboard: "Dashboard",
  live: "Live Inspection",
  history: "Inspection History",
  settings: "Settings",
};

export default function App() {
  const [page, setPage] = useState<AppPage>("dashboard");

  return (
    <div className="min-h-screen bg-[#eef1f4] text-slate-900">
      <div className="flex min-h-screen">
        <Sidebar currentPage={page} onNavigate={setPage} />
        <main className="flex-1 overflow-x-hidden">
          <header className="border-b border-factory-line bg-white/95 px-5 py-4 sm:px-8">
            <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-factory-cyan">
                  FactorySight AI
                </p>
                <h1 className="text-2xl font-semibold text-factory-ink">{pageTitles[page]}</h1>
              </div>
              <div className="text-sm text-slate-500">Automotive quality inspection station</div>
            </div>
          </header>
          <section className="p-5 sm:p-8">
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
