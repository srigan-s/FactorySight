import { BarChart3, Camera, History, Settings, ShieldCheck } from "lucide-react";

export type AppPage = "dashboard" | "live" | "history" | "settings";

type Props = {
  currentPage: AppPage;
  onNavigate: (page: AppPage) => void;
};

const navItems = [
  { id: "dashboard" as const, label: "Dashboard", icon: BarChart3 },
  { id: "live" as const, label: "Live", icon: Camera },
  { id: "history" as const, label: "History", icon: History },
  { id: "settings" as const, label: "Settings", icon: Settings },
];

export default function Sidebar({ currentPage, onNavigate }: Props) {
  return (
    <aside className="hidden min-h-screen w-64 shrink-0 border-r border-slate-800 bg-factory-ink text-white md:block">
      <div className="flex h-full flex-col">
        <div className="border-b border-slate-800 px-5 py-6">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-md bg-factory-cyan">
              <ShieldCheck className="h-6 w-6" />
            </div>
            <div>
              <p className="text-lg font-semibold">FactorySight</p>
              <p className="text-xs uppercase tracking-[0.22em] text-slate-400">AI Station</p>
            </div>
          </div>
        </div>
        <nav className="flex-1 space-y-1 px-3 py-5">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = currentPage === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onNavigate(item.id)}
                className={`flex w-full items-center gap-3 rounded-md px-3 py-3 text-left text-sm font-medium transition ${
                  active ? "bg-white text-factory-ink" : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <Icon className="h-5 w-5" />
                {item.label}
              </button>
            );
          })}
        </nav>
        <div className="border-t border-slate-800 px-5 py-4 text-xs text-slate-400">
          Edge CV quality enforcement
        </div>
      </div>
    </aside>
  );
}
