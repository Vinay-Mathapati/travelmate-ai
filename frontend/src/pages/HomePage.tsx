import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Bot,
  Calendar,
  CloudSun,
  Compass,
  MapPin,
  Route,
  Search,
  ShieldCheck,
  Sparkles,
  Star,
  Users,
  Wallet,
} from 'lucide-react';
import { api } from '../lib/api';
import type { DestinationSummary } from '../types';
import { DestinationImage } from '../components/DestinationImage';

export function HomePage() {
  const navigate = useNavigate();
  const [destinations, setDestinations] = useState<DestinationSummary[]>([]);
  const [searchDest, setSearchDest] = useState('');
  const [travelDate, setTravelDate] = useState('2026-12-20');
  const [travellers, setTravellers] = useState(2);

  useEffect(() => {
    api
      .get<DestinationSummary[]>('/api/destinations?region_scope=karnataka')
      .then((res) => setDestinations(res.data))
      .catch(() => {});
  }, []);

  const handleHeroSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchDest.trim()) {
      navigate(
        `/planner?destination=${encodeURIComponent(searchDest.trim())}&date=${encodeURIComponent(
          travelDate
        )}&travellers=${travellers}`
      );
    } else {
      navigate('/explore');
    }
  };

  const popular = destinations.slice(0, 4);
  const featured = destinations.slice(4, 7);

  return (
    <div className="bg-slate-50">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-navy-900">
        <div className="absolute inset-0">
          <img
            src="https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1800&q=80"
            alt="Western Ghats Misty Mountains"
            className="h-full w-full object-cover opacity-50"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-navy-900/75 via-navy-900/60 to-slate-50" />
        </div>

        <div className="relative mx-auto max-w-7xl px-4 pt-20 pb-28 sm:px-6 lg:px-8 lg:pt-28 lg:pb-36">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-sky-400/30 bg-white/10 px-4 py-1.5 text-xs font-semibold text-sky-200 backdrop-blur-md mb-6">
              <Sparkles className="h-3.5 w-3.5 text-teal-400" />
              Powered by Multi-Agent LangGraph AI, RAG &amp; Open-Meteo
            </div>
            <h1 className="text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl leading-[1.1]">
              Your Journey, <span className="text-teal-400">Intelligently Planned.</span>
            </h1>
            <p className="mt-5 max-w-2xl text-base sm:text-lg text-slate-200 leading-relaxed">
              Discover destinations, create personalized itineraries and travel smarter with AI. Start with
              Karnataka&apos;s iconic mountains, heritage ruins, waterfalls, and coastlines.
            </p>
          </div>

          {/* Large AI Travel Search Bar */}
          <form
            onSubmit={handleHeroSearch}
            className="mt-10 rounded-3xl border border-white/40 bg-white p-3 sm:p-4 shadow-2xl grid grid-cols-1 gap-3 md:grid-cols-12 items-center"
          >
            <div className="md:col-span-5 flex items-center gap-3 rounded-2xl bg-slate-50 px-4 py-3 border border-slate-100">
              <Search className="h-5 w-5 text-teal-600 shrink-0" />
              <div className="w-full">
                <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Destination or Prompt
                </label>
                <input
                  type="text"
                  value={searchDest}
                  onChange={(e) => setSearchDest(e.target.value)}
                  placeholder="Where to? e.g. Chikkamagaluru, Hampi, Coorg..."
                  className="w-full bg-transparent text-sm font-semibold text-navy-900 placeholder:text-slate-400 focus:outline-none"
                />
              </div>
            </div>

            <div className="md:col-span-3 flex items-center gap-3 rounded-2xl bg-slate-50 px-4 py-3 border border-slate-100">
              <Calendar className="h-5 w-5 text-sky-600 shrink-0" />
              <div className="w-full">
                <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Travel Date
                </label>
                <input
                  type="date"
                  value={travelDate}
                  onChange={(e) => setTravelDate(e.target.value)}
                  className="w-full bg-transparent text-sm font-semibold text-navy-900 focus:outline-none"
                />
              </div>
            </div>

            <div className="md:col-span-2 flex items-center gap-3 rounded-2xl bg-slate-50 px-4 py-3 border border-slate-100">
              <Users className="h-5 w-5 text-teal-600 shrink-0" />
              <div className="w-full">
                <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400">
                  Travellers
                </label>
                <select
                  value={travellers}
                  onChange={(e) => setTravellers(Number(e.target.value))}
                  className="w-full bg-transparent text-sm font-semibold text-navy-900 focus:outline-none"
                >
                  {[1, 2, 3, 4, 5, 6, 8, 10].map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? 'Traveller' : 'Travellers'}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="md:col-span-2 flex flex-col gap-1.5">
              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-teal-600 to-sky-600 px-4 py-3.5 text-sm font-bold text-white shadow-md hover:opacity-95 transition"
              >
                {searchDest.trim() ? 'Plan with AI' : 'Explore Destinations'}
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </form>

          {/* Quick Action Pills */}
          <div className="mt-5 flex flex-wrap items-center gap-2.5 text-xs">
            <Link
              to="/explore"
              className="inline-flex items-center gap-1.5 rounded-full bg-white/90 px-4 py-2 font-semibold text-navy-900 shadow-sm hover:bg-white transition"
            >
              <Compass className="h-3.5 w-3.5 text-teal-600" />
              Explore Destinations
            </Link>
            <Link
              to="/assistant"
              className="inline-flex items-center gap-1.5 rounded-full bg-navy-800/80 border border-white/20 px-4 py-2 font-semibold text-white backdrop-blur-md hover:bg-navy-800 transition"
            >
              <Bot className="h-3.5 w-3.5 text-sky-400" />
              Ask AI Assistant
            </Link>
          </div>
        </div>
      </section>

      {/* Popular Destinations Section */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-teal-600">Curated Escapes</span>
            <h2 className="mt-1 text-2xl sm:text-3xl font-extrabold text-navy-900">
              Popular Karnataka Destinations
            </h2>
          </div>
          <Link
            to="/explore"
            className="inline-flex items-center gap-1.5 text-sm font-bold text-teal-700 hover:text-teal-800"
          >
            View all 10+ destinations
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {popular.map((dest) => (
            <div
              key={dest.id}
              onClick={() => navigate(`/explore?highlight=${dest.slug}`)}
              className="group cursor-pointer overflow-hidden rounded-3xl border border-slate-200/80 bg-white shadow-card transition duration-300 hover:-translate-y-1 hover:shadow-soft"
            >
              <div className="relative h-48 overflow-hidden">
                <DestinationImage
                  src={dest.image_url}
                  alt={dest.name}
                  className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
                />
                <div className="absolute top-3 left-3 rounded-full bg-white/90 px-3 py-1 text-[11px] font-bold text-navy-900 backdrop-blur-sm">
                  {dest.category}
                </div>
                <div className="absolute top-3 right-3 flex items-center gap-1 rounded-full bg-navy-900/80 px-2.5 py-1 text-[11px] font-bold text-white">
                  <Star className="h-3 w-3 fill-amber-400 text-amber-400" />
                  {dest.rating}
                </div>
              </div>
              <div className="p-5">
                <h3 className="text-lg font-bold text-navy-900">{dest.name}</h3>
                <p className="mt-0.5 flex items-center gap-1 text-xs text-slate-500">
                  <MapPin className="h-3.5 w-3.5 text-teal-600" />
                  {dest.location_label}
                </p>
                <p className="mt-2.5 line-clamp-2 text-xs leading-relaxed text-slate-600">
                  {dest.short_description}
                </p>
                <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                  <span className="font-semibold text-slate-500">{dest.best_time_to_visit}</span>
                  <span className="font-bold text-teal-700">~₹{dest.estimated_budget_inr.toLocaleString()}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Featured Destinations */}
      <section className="bg-white border-y border-slate-200/70 py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mb-8">
            <span className="text-xs font-bold uppercase tracking-wider text-sky-600">Heritage &amp; Wonders</span>
            <h2 className="mt-1 text-2xl sm:text-3xl font-extrabold text-navy-900">Featured Experiences</h2>
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            {featured.map((dest) => (
              <div
                key={dest.id}
                className="relative overflow-hidden rounded-3xl bg-navy-900 text-white shadow-soft group h-80"
              >
                <DestinationImage
                  src={dest.image_url}
                  alt={dest.name}
                  className="h-full w-full object-cover opacity-70 transition duration-500 group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-navy-900 via-navy-900/35 to-transparent" />
                <div className="absolute inset-x-0 bottom-0 p-6">
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {dest.tags.slice(0, 3).map((t) => (
                      <span
                        key={t}
                        className="rounded-full bg-white/15 px-2.5 py-0.5 text-[10px] font-semibold backdrop-blur-sm"
                      >
                        {t}
                      </span>
                    ))}
                  </div>
                  <h3 className="text-xl font-extrabold">{dest.name}</h3>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-200">{dest.short_description}</p>
                  <button
                    onClick={() => navigate(`/planner?destination=${encodeURIComponent(dest.name)}`)}
                    className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-teal-500 px-4 py-2 text-xs font-bold text-white hover:bg-teal-600 transition"
                  >
                    Generate AI Plan
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Why TravelMate AI */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <span className="text-xs font-bold uppercase tracking-wider text-teal-600">Why TravelMate AI</span>
          <h2 className="mt-2 text-2xl sm:text-3xl font-extrabold text-navy-900">
            Built like a modern AI travel platform
          </h2>
          <p className="mt-3 text-sm text-slate-600">
            Six specialized LangGraph agents combine RAG tourism knowledge, live Open-Meteo forecasts, and
            real geographic routing into one cohesive workspace.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[
            {
              icon: Bot,
              title: 'Multi-Agent RAG AI',
              desc: 'Dedicated Recommendation, Tourist Info, Weather, Route, Budget & Planning agents.',
              color: 'text-teal-600 bg-teal-50',
            },
            {
              icon: CloudSun,
              title: 'Live Weather-Aware Plans',
              desc: 'Real-time Open-Meteo forecasts adjust outdoor waterfalls and treks automatically.',
              color: 'text-sky-600 bg-sky-50',
            },
            {
              icon: Wallet,
              title: 'INR Budget Optimization',
              desc: 'Accurate category breakdowns with instant budget re-optimization and charts.',
              color: 'text-emerald-600 bg-emerald-50',
            },
            {
              icon: Route,
              title: 'Interactive Route Maps',
              desc: 'Visualize multi-destination circuits, hotels, restaurants, and travel durations.',
              color: 'text-indigo-600 bg-indigo-50',
            },
          ].map((feat) => {
            const Icon = feat.icon;
            return (
              <div
                key={feat.title}
                className="rounded-3xl border border-slate-200/80 bg-white p-6 shadow-card hover:shadow-soft transition"
              >
                <div className={`inline-flex h-12 w-12 items-center justify-center rounded-2xl ${feat.color} mb-4`}>
                  <Icon className="h-6 w-6" />
                </div>
                <h3 className="text-base font-bold text-navy-900">{feat.title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-600">{feat.desc}</p>
              </div>
            );
          })}
        </div>

        <div className="mt-12 rounded-3xl bg-gradient-to-r from-navy-900 via-navy-800 to-teal-900 p-8 sm:p-10 text-white flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div>
            <div className="inline-flex items-center gap-2 text-xs font-semibold text-teal-300 mb-2">
              <ShieldCheck className="h-4 w-4" />
              Verified Tourism Data &amp; Scalable Architecture
            </div>
            <h3 className="text-2xl font-extrabold">Ready to craft your Karnataka itinerary?</h3>
            <p className="mt-1 text-sm text-slate-300">
              Start planning in seconds or chat with our multilingual assistant in English, Kannada, or Hindi.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link
              to="/planner"
              className="rounded-2xl bg-teal-500 px-6 py-3 text-sm font-bold text-white hover:bg-teal-400 transition"
            >
              Launch AI Planner
            </Link>
            <Link
              to="/assistant"
              className="rounded-2xl border border-white/25 bg-white/10 px-6 py-3 text-sm font-bold text-white hover:bg-white/20 transition"
            >
              Open AI Chat
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
