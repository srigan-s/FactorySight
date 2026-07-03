import { BarChart3, Camera, History, Home, Settings } from "lucide-react";
import martinreaLogo from "../assets/martinrea.png";

export type AppPage = "intro" | "dashboard" | "live" | "history" | "settings";

type Props = {
  currentPage: AppPage;
  onNavigate: (page: AppPage) => void;
};

const navItems = [
  { id: "intro" as const, label: "Overview", icon: Home },
  { id: "dashboard" as const, label: "Dashboard", icon: BarChart3 },
  { id: "live" as const, label: "Live", icon: Camera },
  { id: "history" as const, label: "History", icon: History },
  { id: "settings" as const, label: "Settings", icon: Settings },
];

export default function Sidebar({ currentPage, onNavigate }: Props) {
  return (
    <aside className="hidden min-h-screen w-72 shrink-0 border-r border-slate-800 bg-factory-navy text-white md:block">
      <div className="flex h-full flex-col">
        <div className="border-b border-white/10 px-5 py-6">
          <div className="flex items-center gap-4">
            <img src={martinreaLogo} alt="Martinrea logo" className="h-12 w-12 rounded-md bg-white object-contain p-1" />
            <div>
              <p className="text-lg font-semibold">FactorySight QA</p>
              <p className="text-xs uppercase tracking-[0.22em] text-slate-400">Martinrea Demo</p>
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
                  active ? "bg-white text-factory-ink" : "text-slate-300 hover:bg-white/10 hover:text-white"
                }`}
              >
                <Icon className="h-5 w-5" />
                {item.label}
              </button>
            );
          })}
        </nav>
        <div className="border-t border-white/10 px-5 py-4 text-xs leading-5 text-slate-400">
          Python + OpenCV edge QA inspection
        </div>
      </div>
    </aside>
  );
}
