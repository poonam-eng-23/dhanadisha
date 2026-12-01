import React, { useState } from "react";
import {
  Award,
  BookOpen,
  Calculator,
  Globe,
  Home,
  Landmark,
  Menu,
  MessageCircle,
  PiggyBank,
  Scale,
  Settings,
  ShieldAlert,
  Sparkles,
  UserCheck,
  WifiOff,
  X,
  Zap,
} from "lucide-react";
import DhanadishaLogo from "../assets/DhanadishaLogo";
import { useApp } from "../context/AppContext";
import { SUPPORTED_LANGUAGES } from "../translations";

export const NAV_ITEMS = [
  { id: "home", key: "nav.home", icon: Home },
  { id: "profile", key: "nav.profile", icon: UserCheck },
  { id: "learn", key: "nav.learn", icon: BookOpen },
  { id: "budget", key: "nav.budget", icon: Calculator },
  { id: "savings", key: "nav.savings", icon: PiggyBank },
  { id: "schemes", key: "nav.schemes", icon: Landmark },
  { id: "loanlens", key: "nav.loanlens", icon: Scale },
  { id: "futureshock", key: "nav.futureshock", icon: Zap },
  { id: "fraudshield", key: "nav.fraudshield", icon: ShieldAlert },
  { id: "saathi", key: "nav.saathi", icon: MessageCircle },
  { id: "progress", key: "nav.progress", icon: Award },
  { id: "settings", key: "nav.settings", icon: Settings },
];

export default function Layout({ children }) {
  const {
    activeTab,
    setActiveTab,
    languageCode,
    updatePreferences,
    isOffline,
    demoMode,
    toggleDemoMode,
    t,
    toast,
    profile,
  } = useApp();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleNav = (id) => {
    setActiveTab(id);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-[#F4F6F5]">
      {/* Desktop Left Sidebar */}
      <aside className="hidden lg:flex lg:flex-col lg:w-72 bg-[#145A43] text-white shrink-0 shadow-xl">
        <div className="p-5 border-b border-white/15 bg-[#114d39]">
          <div className="flex items-center gap-3">
            <DhanadishaLogo size={42} />
            <div>
              <h1 className="font-extrabold text-lg tracking-wide">{t("brandName")}</h1>
              <p className="text-[11px] text-[#E9F5EF]/90 leading-snug">{t("tagline")}</p>
            </div>
          </div>
          <div className="mt-3 flex gap-1.5 text-[10px] font-bold">
            <span className="px-2 py-0.5 rounded-full bg-white/15">{t("pillars.understand")}</span>
            <span className="px-2 py-0.5 rounded-full bg-white/15">{t("pillars.practise")}</span>
            <span className="px-2 py-0.5 rounded-full bg-[#E9A23B] text-[#19324D]">{t("pillars.improve")}</span>
          </div>
        </div>

        <nav className="flex-1 overflow-y-auto p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleNav(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-left text-sm font-semibold transition ${
                  active
                    ? "bg-[#FFF9EF] text-[#145A43] shadow-sm"
                    : "text-[#E9F5EF] hover:bg-white/10"
                }`}
              >
                <Icon className={`w-5 h-5 shrink-0 ${active ? "text-[#218C68]" : "text-[#E9F5EF]/80"}`} />
                <span className="truncate">{t(item.key)}</span>
              </button>
            );
          })}
        </nav>

        <div className="p-4 border-t border-white/15 space-y-2.5 bg-[#114d39]">
          <button
            type="button"
            onClick={() => toggleDemoMode(!demoMode)}
            className={`w-full flex items-center justify-center gap-2 py-2 px-3 rounded-xl text-xs font-bold transition ${
              demoMode
                ? "bg-[#E9A23B] text-[#19324D]"
                : "bg-white/15 text-white hover:bg-white/25"
            }`}
          >
            <Sparkles className="w-4 h-4" />
            <span>{demoMode ? t("common.exitDemo") : t("common.demoMode")}</span>
          </button>
          <div className="text-[11px] text-[#E9F5EF]/80 text-center">
            {t("common.level")}: <span className="font-bold text-white">{profile?.learning_level || "Beginner"}</span>
          </div>
        </div>
      </aside>

      {/* Main Content Shell */}
      <div className="flex-1 flex flex-col min-w-0 pb-20 lg:pb-6">
        {/* Top Utility Header */}
        <header className="sticky top-0 z-30 bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between gap-3 shadow-sm">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileMenuOpen(true)}
              className="lg:hidden p-2 rounded-xl bg-[#E9F5EF] text-[#145A43]"
              aria-label="Open navigation menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="lg:hidden flex items-center gap-2">
              <DhanadishaLogo size={32} />
              <span className="font-extrabold text-[#145A43] text-base">DHANADISHA</span>
            </div>
            <div className="hidden lg:block text-sm font-semibold text-[#19324D]">
              {NAV_ITEMS.find((n) => n.id === activeTab) ? t(NAV_ITEMS.find((n) => n.id === activeTab).key) : ""}
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            {isOffline && (
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#E9A23B]/20 text-[#19324D] text-xs font-bold">
                <WifiOff className="w-3.5 h-3.5 text-[#E9A23B]" />
                <span className="hidden sm:inline">{t("common.offlineBadge")}</span>
              </span>
            )}
            {demoMode && (
              <span className="hidden sm:inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#E9A23B] text-[#19324D] text-xs font-bold">
                <Sparkles className="w-3.5 h-3.5" />
                {t("common.demoMode")}
              </span>
            )}
            <div className="flex items-center gap-1.5 bg-[#E9F5EF] px-2.5 py-1.5 rounded-xl border border-[#218C68]/20">
              <Globe className="w-4 h-4 text-[#145A43]" />
              <select
                aria-label="Select language"
                value={languageCode}
                onChange={(e) => updatePreferences({ language_code: e.target.value })}
                className="bg-transparent text-xs sm:text-sm font-bold text-[#145A43] focus:outline-none cursor-pointer"
              >
                {SUPPORTED_LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.nativeName} ({lang.name})
                  </option>
                ))}
              </select>
            </div>
          </div>
        </header>

        {/* Demo Mode Notice Banner */}
        {demoMode && (
          <div className="bg-[#FFF9EF] border-b border-[#E9A23B]/40 px-4 py-2 text-xs sm:text-sm flex flex-wrap items-center justify-between gap-2">
            <span className="text-[#19324D] font-medium">
              Exploring <strong>Sample Farmer Household (Ramesh & Kaveri Gowda, Mandya)</strong> with fictional demonstration figures.
            </span>
            <button
              type="button"
              onClick={() => toggleDemoMode(false)}
              className="px-3 py-1 rounded-lg bg-[#145A43] text-white text-xs font-bold"
            >
              {t("common.exitDemo")}
            </button>
          </div>
        )}

        {/* Toast Banner */}
        {toast && (
          <div
            className={`fixed top-16 right-4 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-semibold flex items-center gap-2 ${
              toast.type === "error"
                ? "bg-red-600 text-white"
                : "bg-[#145A43] text-white border border-[#E9A23B]"
            }`}
          >
            <span>{toast.message}</span>
          </div>
        )}

        {/* Main Active Module View */}
        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>

      {/* Mobile Slide-Over Menu */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/50" onClick={() => setMobileMenuOpen(false)} />
          <div className="relative w-72 max-w-[85vw] bg-[#145A43] text-white flex flex-col h-full shadow-2xl">
            <div className="p-4 flex items-center justify-between border-b border-white/15">
              <div className="flex items-center gap-2.5">
                <DhanadishaLogo size={36} />
                <span className="font-extrabold">DHANADISHA</span>
              </div>
              <button type="button" onClick={() => setMobileMenuOpen(false)} className="p-1.5 rounded-lg bg-white/10">
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto p-3 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleNav(item.id)}
                    className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-left text-sm font-semibold ${
                      active ? "bg-[#FFF9EF] text-[#145A43]" : "text-[#E9F5EF] hover:bg-white/10"
                    }`}
                  >
                    <Icon className="w-5 h-5 shrink-0" />
                    <span>{t(item.key)}</span>
                  </button>
                );
              })}
            </nav>
            <div className="p-3 border-t border-white/15">
              <button
                type="button"
                onClick={() => {
                  toggleDemoMode(!demoMode);
                  setMobileMenuOpen(false);
                }}
                className="w-full py-2.5 px-3 rounded-xl bg-[#E9A23B] text-[#19324D] font-bold text-xs"
              >
                {demoMode ? t("common.exitDemo") : t("common.demoMode")}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Mobile Bottom Quick Navigation */}
      <nav className="lg:hidden fixed bottom-0 left-0 right-0 z-30 bg-white border-t border-gray-200 grid grid-cols-5 py-1.5 px-1 shadow-lg">
        {[
          { id: "home", icon: Home, label: t("nav.home") },
          { id: "learn", icon: BookOpen, label: "Learn" },
          { id: "budget", icon: Calculator, label: "Budget" },
          { id: "fraudshield", icon: ShieldAlert, label: "Safety" },
          { id: "saathi", icon: MessageCircle, label: "Saathi" },
        ].map((b) => {
          const Icon = b.icon;
          const active = activeTab === b.id;
          return (
            <button
              key={b.id}
              type="button"
              onClick={() => handleNav(b.id)}
              className={`flex flex-col items-center justify-center py-1 rounded-lg text-[11px] font-semibold ${
                active ? "text-[#145A43] bg-[#E9F5EF]" : "text-gray-600"
              }`}
            >
              <Icon className="w-5 h-5 mb-0.5" />
              <span className="truncate max-w-[64px]">{b.label}</span>
            </button>
          );
        })}
      </nav>
    </div>
  );
}
