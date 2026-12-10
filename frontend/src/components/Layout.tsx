import React, { useState } from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import {
  BookmarkCheck,
  Bot,
  Compass,
  Home,
  LogOut,
  Map,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  Route,
  Sparkles,
  User as UserIcon,
  Wallet,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { AuthModal } from './AuthModal';

const PRIMARY_NAV = [
  { label: 'Home', to: '/', icon: Home },
  { label: 'Explore', to: '/explore', icon: Compass },
  { label: 'Plan a Trip', to: '/planner', icon: Route },
  { label: 'My Trips', to: '/my-trips', icon: BookmarkCheck },
  { label: 'AI Assistant', to: '/assistant', icon: Bot },
];

const SIDEBAR_TOOLS = [
  { label: 'Interactive Map', to: '/map', icon: Map },
  { label: 'Budget Calculator', to: '/budget', icon: Wallet },
];

export function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout, setAuthModalOpen } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const location = useLocation();
  const isHome = location.pathname === '/';

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-navy-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            {!isHome && (
              <button
                onClick={() => setSidebarOpen((s) => !s)}
                className="hidden lg:inline-flex items-center justify-center rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 transition"
                title={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
              >
                {sidebarOpen ? <PanelLeftClose className="h-4 w-4" /> : <PanelLeftOpen className="h-4 w-4" />}
              </button>
            )}
            <Link to="/" className="flex items-center gap-2.5 group">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-teal-600 to-sky-500 text-white shadow-sm group-hover:scale-105 transition">
                <Compass className="h-5 w-5" />
              </div>
              <div className="leading-tight">
                <span className="text-lg font-extrabold tracking-tight text-navy-900">
                  TravelMate <span className="text-teal-600">AI</span>
                </span>
                <span className="hidden sm:block text-[10px] font-medium uppercase tracking-wider text-slate-400">
                  Karnataka & India Guide
                </span>
              </div>
            </Link>
          </div>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center gap-1">
            {PRIMARY_NAV.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-sm font-semibold transition ${
                      isActive
                        ? 'bg-teal-50 text-teal-700'
                        : 'text-slate-600 hover:bg-slate-100 hover:text-navy-900'
                    }`
                  }
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </NavLink>
              );
            })}
            <NavLink
              to="/map"
              className={({ isActive }) =>
                `hidden md:flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-semibold transition ${
                  isActive ? 'bg-teal-50 text-teal-700' : 'text-slate-600 hover:bg-slate-100 hover:text-navy-900'
                }`
              }
            >
              <Map className="h-4 w-4" />
              Map
            </NavLink>
            <NavLink
              to="/budget"
              className={({ isActive }) =>
                `hidden md:flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-semibold transition ${
                  isActive ? 'bg-teal-50 text-teal-700' : 'text-slate-600 hover:bg-slate-100 hover:text-navy-900'
                }`
              }
            >
              <Wallet className="h-4 w-4" />
              Budget
            </NavLink>
          </nav>

          {/* Right Auth & CTA */}
          <div className="flex items-center gap-2.5">
            {user ? (
              <div className="hidden sm:flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 py-1 pl-3 pr-1.5">
                <UserIcon className="h-4 w-4 text-teal-600" />
                <span className="max-w-[130px] truncate text-xs font-semibold text-navy-900">
                  {user.full_name}
                </span>
                <button
                  onClick={logout}
                  className="rounded-full p-1.5 text-slate-500 hover:bg-white hover:text-red-600 transition"
                  title="Sign out"
                >
                  <LogOut className="h-3.5 w-3.5" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setAuthModalOpen(true)}
                className="hidden sm:inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-navy-800 transition"
              >
                <Sparkles className="h-3.5 w-3.5 text-sky-400" />
                Sign In
              </button>
            )}

            <button
              onClick={() => setMobileOpen((o) => !o)}
              className="inline-flex md:hidden items-center justify-center rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-100"
              aria-label="Toggle navigation"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="border-t border-slate-100 bg-white px-4 py-3 md:hidden space-y-1">
            {[...PRIMARY_NAV, ...SIDEBAR_TOOLS].map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 rounded-xl px-3.5 py-2.5 text-sm font-semibold ${
                      isActive ? 'bg-teal-50 text-teal-700' : 'text-slate-700 hover:bg-slate-50'
                    }`
                  }
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </NavLink>
              );
            })}
            <div className="pt-2 border-t border-slate-100">
              {user ? (
                <div className="flex items-center justify-between px-3 py-2">
                  <span className="text-xs font-semibold text-navy-900">{user.full_name}</span>
                  <button onClick={logout} className="text-xs font-semibold text-red-600">
                    Sign Out
                  </button>
                </div>
              ) : (
                <button
                  onClick={() => {
                    setMobileOpen(false);
                    setAuthModalOpen(true);
                  }}
                  className="w-full rounded-xl bg-navy-900 py-2.5 text-xs font-semibold text-white"
                >
                  Sign In / Register
                </button>
              )}
            </div>
          </div>
        )}
      </header>

      {/* Main Content with Optional Desktop Sidebar on App Pages */}
      <div className="flex-1 flex">
        {!isHome && sidebarOpen && (
          <aside className="hidden lg:flex w-64 shrink-0 flex-col border-r border-slate-200/80 bg-white px-4 py-6">
            <p className="px-3 mb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">
              Workspace
            </p>
            <div className="space-y-1">
              {[...PRIMARY_NAV, ...SIDEBAR_TOOLS].map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-semibold transition ${
                        isActive
                          ? 'bg-gradient-to-r from-teal-50 to-sky-50 text-teal-700 border border-teal-100'
                          : 'text-slate-600 hover:bg-slate-50 hover:text-navy-900'
                      }`
                    }
                  >
                    <Icon className="h-4 w-4" />
                    {item.label}
                  </NavLink>
                );
              })}
            </div>

            <div className="mt-auto rounded-2xl border border-teal-100 bg-gradient-to-br from-teal-50/80 to-sky-50/80 p-4">
              <div className="flex items-center gap-2 text-xs font-bold text-teal-800 mb-1">
                <Sparkles className="h-4 w-4 text-teal-600" />
                Multi-Agent AI Active
              </div>
              <p className="text-[11px] leading-relaxed text-slate-600">
                LangGraph orchestrates Recommendation, RAG Info, Open-Meteo Weather, Route & Budget agents.
              </p>
            </div>
          </aside>
        )}

        <main className="flex-1 min-w-0">{children}</main>
      </div>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-teal-600 to-sky-500 text-white">
                <Compass className="h-4 w-4" />
              </div>
              <span className="text-base font-extrabold text-navy-900">
                TravelMate <span className="text-teal-600">AI</span>
              </span>
            </div>
            <p className="mt-2 max-w-md text-xs text-slate-500">
              Intelligent travel planning & tourism guide starting with Karnataka, architected for pan-India and
              international journeys.
            </p>
          </div>
          <div className="flex flex-col items-start md:items-end gap-3">
            <div className="flex flex-wrap gap-6 text-xs font-medium text-slate-600">
              <Link to="/explore" className="hover:text-teal-600">
                Explore Destinations
              </Link>
              <Link to="/planner" className="hover:text-teal-600">
                AI Travel Planner
              </Link>
              <Link to="/assistant" className="hover:text-teal-600">
                AI Chatbot
              </Link>
              <Link to="/map" className="hover:text-teal-600">
                Interactive Map
              </Link>
              <Link to="/budget" className="hover:text-teal-600">
                Budget Calculator
              </Link>
            </div>
            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-500">
              <a href="mailto:hello@travelmate.ai" className="font-medium text-slate-600 hover:text-teal-600">
                hello@travelmate.ai
              </a>
              <span aria-hidden="true">·</span>
              <a
                href="https://github.com"
                target="_blank"
                rel="noreferrer"
                className="hover:text-teal-600 transition"
              >
                GitHub
              </a>
              <a
                href="https://x.com"
                target="_blank"
                rel="noreferrer"
                className="hover:text-teal-600 transition"
              >
                X / Twitter
              </a>
              <a
                href="https://linkedin.com"
                target="_blank"
                rel="noreferrer"
                className="hover:text-teal-600 transition"
              >
                LinkedIn
              </a>
            </div>
          </div>
        </div>
      </footer>

      <AuthModal />
    </div>
  );
}
