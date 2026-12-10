import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { IndianRupee, Loader2, RefreshCw, Sparkles, TrendingDown, Wallet } from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import type { DestinationSummary, GeneratedTripPlan, TravelBudget } from '../types';

const COLORS = ['#0D9488', '#0EA5E9', '#6366F1', '#F59E0B', '#64748B'];

export function BudgetPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [destinations, setDestinations] = useState<DestinationSummary[]>([]);
  const [destination, setDestination] = useState(searchParams.get('destination') || 'Chikkamagaluru');
  const [startingLocation, setStartingLocation] = useState('Bengaluru');
  const [numDays, setNumDays] = useState(3);
  const [numTravellers, setNumTravellers] = useState(2);
  const [totalBudget, setTotalBudget] = useState(12000);
  const [travelType, setTravelType] = useState('Friends');

  const [budget, setBudget] = useState<TravelBudget | null>(null);
  const [regenPlan, setRegenPlan] = useState<GeneratedTripPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get<DestinationSummary[]>('/api/destinations?region_scope=all')
      .then((res) => setDestinations(res.data))
      .catch(() => {});

    const stored = localStorage.getItem('travelmate_last_plan');
    if (stored) {
      try {
        const parsed = JSON.parse(stored) as GeneratedTripPlan;
        if (!searchParams.get('destination')) {
          setDestination(parsed.destination_name);
        }
        setNumDays(parsed.num_days);
        setBudget(parsed.budget);
        setTotalBudget(parsed.budget.total_budget_inr);
      } catch {}
    }
  }, []);

  const calculateBudget = async (customAllocations?: Record<string, number>) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/api/budget/optimize', {
        destination,
        starting_location: startingLocation,
        num_days: numDays,
        num_travellers: numTravellers,
        total_budget_inr: totalBudget,
        travel_type: travelType,
        interests: ['Nature', 'Culture'],
        custom_allocations: customAllocations,
      });
      setBudget(res.data.budget);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    calculateBudget();
  }, [destination, startingLocation, numDays, numTravellers, totalBudget, travelType]);

  const regenerateItineraryForBudget = async () => {
    setRegenerating(true);
    setError('');
    try {
      const dep = new Date('2026-12-20');
      const ret = new Date(dep);
      ret.setDate(dep.getDate() + Math.max(0, numDays - 1));
      const res = await api.post<GeneratedTripPlan>('/api/trips/generate', {
        starting_location: startingLocation,
        destination,
        departure_date: dep.toISOString().slice(0, 10),
        return_date: ret.toISOString().slice(0, 10),
        num_travellers: numTravellers,
        total_budget_inr: totalBudget,
        travel_type: travelType,
        interests: ['Nature', 'History', 'Food'],
      });
      setRegenPlan(res.data);
      setBudget(res.data.budget);
      localStorage.setItem('travelmate_last_plan', JSON.stringify(res.data));
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setRegenerating(false);
    }
  };

  const handleCategoryChange = (key: keyof TravelBudget, val: number) => {
    if (!budget) return;
    const updated = {
      transportation_inr: budget.transportation_inr,
      accommodation_inr: budget.accommodation_inr,
      food_inr: budget.food_inr,
      sightseeing_inr: budget.sightseeing_inr,
      other_inr: budget.other_inr,
      [key]: Math.max(0, val),
    };
    calculateBudget(updated);
  };

  const chartData = budget
    ? [
        { name: 'Transportation', value: budget.transportation_inr, key: 'transportation_inr' },
        { name: 'Accommodation', value: budget.accommodation_inr, key: 'accommodation_inr' },
        { name: 'Food', value: budget.food_inr, key: 'food_inr' },
        { name: 'Sightseeing', value: budget.sightseeing_inr, key: 'sightseeing_inr' },
        { name: 'Other', value: budget.other_inr, key: 'other_inr' },
      ]
    : [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-6">
      <div>
        <span className="text-xs font-bold uppercase tracking-wider text-teal-600">Financial Planning</span>
        <h1 className="mt-1 text-3xl font-extrabold text-navy-900">Travel Budget Calculator</h1>
        <p className="mt-1 text-sm text-slate-600">
          Adjust your target INR budget and expense categories, then regenerate your itinerary accordingly.
        </p>
      </div>

      {error && <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}

      {/* Top Controls */}
      <div className="grid grid-cols-1 gap-4 rounded-3xl border border-slate-200 bg-white p-6 shadow-card sm:grid-cols-2 lg:grid-cols-5 items-end">
        <div>
          <label className="mb-1 block text-xs font-bold text-slate-600">Destination</label>
          <select
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm font-semibold focus:outline-none"
          >
            {destinations.map((d) => (
              <option key={d.id} value={d.name}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-1 block text-xs font-bold text-slate-600">From City</label>
          <input
            type="text"
            value={startingLocation}
            onChange={(e) => setStartingLocation(e.target.value)}
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm font-semibold focus:outline-none"
          />
        </div>

        <div>
          <label className="mb-1 block text-xs font-bold text-slate-600">Days / Travellers</label>
          <div className="flex gap-2">
            <input
              type="number"
              min={1}
              max={14}
              value={numDays}
              onChange={(e) => setNumDays(Math.max(1, Number(e.target.value)))}
              className="w-1/2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm font-semibold focus:outline-none"
              title="Days"
            />
            <input
              type="number"
              min={1}
              max={20}
              value={numTravellers}
              onChange={(e) => setNumTravellers(Math.max(1, Number(e.target.value)))}
              className="w-1/2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm font-semibold focus:outline-none"
              title="Travellers"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-bold text-slate-600">Target Budget (₹)</label>
          <input
            type="number"
            min={2000}
            step={500}
            value={totalBudget}
            onChange={(e) => setTotalBudget(Math.max(2000, Number(e.target.value)))}
            className="w-full rounded-xl border border-teal-300 bg-teal-50/40 px-3 py-2.5 text-sm font-extrabold text-navy-900 focus:outline-none"
          />
        </div>

        <button
          onClick={regenerateItineraryForBudget}
          disabled={regenerating}
          className="flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-teal-600 to-sky-600 px-4 py-3 text-xs font-bold text-white shadow-md hover:opacity-95 disabled:opacity-60"
        >
          {regenerating ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
          Regenerate Itinerary
        </button>
      </div>

      {/* KPI Cards */}
      {budget && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
            <div className="flex items-center justify-between text-xs font-bold uppercase text-slate-400">
              Total Estimated Expenses
              <Wallet className="h-4 w-4 text-teal-600" />
            </div>
            <p className="mt-2 text-3xl font-extrabold text-navy-900">
              ₹{budget.total_estimated_inr.toLocaleString()}
            </p>
            <p className="mt-1 text-xs text-slate-500">Target Budget: ₹{budget.total_budget_inr.toLocaleString()}</p>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
            <div className="flex items-center justify-between text-xs font-bold uppercase text-slate-400">
              Per-Person Expense
              <IndianRupee className="h-4 w-4 text-sky-600" />
            </div>
            <p className="mt-2 text-3xl font-extrabold text-sky-700">₹{budget.per_person_inr.toLocaleString()}</p>
            <p className="mt-1 text-xs text-slate-500">
              Split across {numTravellers} {numTravellers === 1 ? 'traveller' : 'travellers'}
            </p>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
            <div className="flex items-center justify-between text-xs font-bold uppercase text-slate-400">
              Budget Remaining
              <TrendingDown className="h-4 w-4 text-emerald-600" />
            </div>
            <p
              className={`mt-2 text-3xl font-extrabold ${
                budget.remaining_inr >= 0 ? 'text-emerald-700' : 'text-red-600'
              }`}
            >
              {budget.remaining_inr >= 0 ? `₹${budget.remaining_inr.toLocaleString()}` : `-₹${Math.abs(budget.remaining_inr).toLocaleString()}`}
            </p>
            <p className="mt-1 text-xs text-slate-500">{budget.notes}</p>
          </div>
        </div>
      )}

      {/* Charts + Editable Category Sliders */}
      {budget && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-5 rounded-3xl border border-slate-200 bg-white p-6 shadow-card space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-extrabold text-navy-900">Customize Categories (INR)</h2>
              {loading && <Loader2 className="h-4 w-4 animate-spin text-teal-600" />}
            </div>

            {chartData.map((item, idx) => (
              <div key={item.key} className="space-y-1.5">
                <div className="flex justify-between text-xs font-bold">
                  <span className="flex items-center gap-2 text-navy-900">
                    <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: COLORS[idx] }} />
                    {item.name}
                  </span>
                  <span className="text-slate-600">₹{item.value.toLocaleString()}</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={Math.max(totalBudget, 20000)}
                  step={100}
                  value={item.value}
                  onChange={(e) => handleCategoryChange(item.key as keyof TravelBudget, Number(e.target.value))}
                  className="w-full accent-teal-600"
                />
              </div>
            ))}
          </div>

          <div className="lg:col-span-7 rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
            <h2 className="text-base font-extrabold text-navy-900 mb-4">Visual Expense Breakdown</h2>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={chartData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={52}
                    outerRadius={88}
                    paddingAngle={3}
                  >
                    {chartData.map((_, idx) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v: number) => `₹${v.toLocaleString()}`} />
                </PieChart>
              </ResponsiveContainer>

              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 10 }} />
                  <Tooltip formatter={(v: number) => `₹${v.toLocaleString()}`} />
                  <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                    {chartData.map((_, idx) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* Regenerated Itinerary Preview */}
      {regenPlan && (
        <div className="rounded-3xl border border-teal-200 bg-white p-6 shadow-card">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-teal-600" />
              <h2 className="text-lg font-extrabold text-navy-900">
                Budget-Optimized Itinerary for {regenPlan.destination_name}
              </h2>
            </div>
            <button
              onClick={() => navigate(`/planner?destination=${encodeURIComponent(regenPlan.destination_name)}`)}
              className="rounded-xl bg-navy-900 px-4 py-2 text-xs font-bold text-white"
            >
              Open Full Editor in Planner
            </button>
          </div>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            {regenPlan.itinerary_days.map((d) => (
              <div key={d.day_number} className="rounded-2xl bg-slate-50 p-4 border border-slate-100 text-xs">
                <div className="flex justify-between font-bold text-navy-900 mb-2">
                  <span>Day {d.day_number}: {d.title}</span>
                  <span className="text-teal-700">₹{d.estimated_expenses_inr.toLocaleString()}</span>
                </div>
                <p className="text-slate-500 mb-2">{d.suggested_visit_duration} · {d.estimated_distance_km} km</p>
                <ul className="space-y-1 text-slate-700">
                  {d.places_to_visit.map((p, idx) => (
                    <li key={idx}>• {p.name} ({p.duration_hours}h)</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
