import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  BookmarkPlus,
  CheckCircle2,
  Clock,
  CloudSun,
  Edit3,
  IndianRupee,
  Loader2,
  Map,
  MapPin,
  RefreshCw,
  Route,
  Sparkles,
  Wallet,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import { useAuth } from '../context/AuthContext';
import type { DestinationSummary, GeneratedTripPlan, ItineraryDay } from '../types';

const TRAVEL_TYPES = ['Family', 'Friends', 'Solo', 'Couple'];
const INTERESTS = ['Nature', 'Adventure', 'Beaches', 'History', 'Food', 'Culture'];

export function PlannerPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user, setAuthModalOpen } = useAuth();

  const [destinations, setDestinations] = useState<DestinationSummary[]>([]);
  const [startingLocation, setStartingLocation] = useState('Bengaluru');
  const [destination, setDestination] = useState(searchParams.get('destination') || 'Chikkamagaluru');
  const [departureDate, setDepartureDate] = useState(searchParams.get('date') || '2026-12-20');
  const [returnDate, setReturnDate] = useState('2026-12-22');
  const [numTravellers, setNumTravellers] = useState(Number(searchParams.get('travellers') || 2));
  const [totalBudget, setTotalBudget] = useState(12000);
  const [travelType, setTravelType] = useState('Friends');
  const [interests, setInterests] = useState<string[]>(['Nature', 'Adventure']);

  const [plan, setPlan] = useState<GeneratedTripPlan | null>(null);
  const [editingDay, setEditingDay] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  useEffect(() => {
    api
      .get<DestinationSummary[]>('/api/destinations?region_scope=all')
      .then((res) => setDestinations(res.data))
      .catch(() => {});
  }, []);

  const toggleInterest = (item: string) => {
    setInterests((prev) =>
      prev.includes(item) ? (prev.length > 1 ? prev.filter((i) => i !== item) : prev) : [...prev, item]
    );
  };

  const generatePlan = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setError('');
    setStatusMsg('');

    if (new Date(returnDate) < new Date(departureDate)) {
      setError('Return date must be on or after the departure date.');
      return;
    }

    setLoading(true);
    try {
      const res = await api.post<GeneratedTripPlan>('/api/trips/generate', {
        starting_location: startingLocation,
        destination,
        departure_date: departureDate,
        return_date: returnDate,
        num_travellers: numTravellers,
        total_budget_inr: totalBudget,
        travel_type: travelType,
        interests,
      });
      setPlan(res.data);
      setEditingDay(null);
      localStorage.setItem('travelmate_last_plan', JSON.stringify(res.data));
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateDayField = (dayNumber: number, field: keyof ItineraryDay, value: any) => {
    if (!plan) return;
    setPlan({
      ...plan,
      itinerary_days: plan.itinerary_days.map((d) =>
        d.day_number === dayNumber ? { ...d, [field]: value } : d
      ),
    });
  };

  const handleSaveTrip = async () => {
    if (!plan) return;
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    setSaving(true);
    setError('');
    setStatusMsg('');
    try {
      await api.post('/api/trips', {
        title: `${plan.destination_name} (${plan.num_days}D ${travelType} Trip)`,
        starting_location: startingLocation,
        destination_id: plan.destination_id,
        destination_name: plan.destination_name,
        departure_date: departureDate,
        return_date: returnDate,
        num_days: plan.num_days,
        num_travellers: numTravellers,
        total_budget_inr: totalBudget,
        travel_type: travelType,
        interests,
        weather_summary: plan.weather_summary,
        route_summary: plan.route_summary,
        ai_mode: plan.ai_mode,
        itinerary_days: plan.itinerary_days,
        budget: plan.budget,
      });
      setStatusMsg('Itinerary saved to My Trips!');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-8">
        <span className="text-xs font-bold uppercase tracking-wider text-teal-600">LangGraph Multi-Agent Planner</span>
        <h1 className="mt-1 text-3xl font-extrabold text-navy-900">AI Travel Planner</h1>
        <p className="mt-1 text-sm text-slate-600">
          Enter your preferences to generate a weather-aware, budget-optimized day-wise itinerary.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12 items-start">
        {/* Form Panel */}
        <form
          onSubmit={generatePlan}
          className="lg:col-span-4 rounded-3xl border border-slate-200 bg-white p-6 shadow-card space-y-4"
        >
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-1">
            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Starting Location</label>
              <input
                type="text"
                required
                value={startingLocation}
                onChange={(e) => setStartingLocation(e.target.value)}
                placeholder="e.g. Bengaluru, Mysuru, Mangaluru"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-medium focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Destination</label>
              <input
                list="karnataka-destinations"
                required
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                placeholder="Select or type destination"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-medium focus:border-teal-500 focus:bg-white focus:outline-none"
              />
              <datalist id="karnataka-destinations">
                {destinations.map((d) => (
                  <option key={d.id} value={d.name} />
                ))}
              </datalist>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Departure Date</label>
              <input
                type="date"
                required
                value={departureDate}
                onChange={(e) => setDepartureDate(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-xs font-semibold focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Return Date</label>
              <input
                type="date"
                required
                value={returnDate}
                onChange={(e) => setReturnDate(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-xs font-semibold focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Travellers</label>
              <input
                type="number"
                min={1}
                max={30}
                required
                value={numTravellers}
                onChange={(e) => setNumTravellers(Math.max(1, Number(e.target.value)))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-semibold focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-bold text-slate-600">Total Budget (INR ₹)</label>
              <input
                type="number"
                min={1000}
                step={500}
                required
                value={totalBudget}
                onChange={(e) => setTotalBudget(Math.max(1000, Number(e.target.value)))}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-semibold focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-slate-600">Travel Type</label>
            <div className="grid grid-cols-2 gap-2">
              {TRAVEL_TYPES.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setTravelType(t)}
                  className={`rounded-xl py-2 text-xs font-bold border transition ${
                    travelType === t
                      ? 'border-teal-600 bg-teal-50 text-teal-800'
                      : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-bold text-slate-600">Interests</label>
            <div className="flex flex-wrap gap-2">
              {INTERESTS.map((item) => {
                const active = interests.includes(item);
                return (
                  <button
                    key={item}
                    type="button"
                    onClick={() => toggleInterest(item)}
                    className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                      active
                        ? 'bg-navy-900 text-white'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    {item}
                  </button>
                );
              })}
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-teal-600 to-sky-600 py-3.5 text-sm font-bold text-white shadow-md hover:opacity-95 transition disabled:opacity-60"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Generate My AI Travel Plan
          </button>
        </form>

        {/* Results Panel */}
        <div className="lg:col-span-8 space-y-6">
          {error && (
            <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
          )}
          {statusMsg && (
            <div className="flex items-center justify-between rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm font-semibold text-emerald-800">
              <span className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4" />
                {statusMsg}
              </span>
              <button
                onClick={() => navigate('/my-trips')}
                className="rounded-lg bg-emerald-700 px-3 py-1.5 text-xs text-white"
              >
                Open My Trips
              </button>
            </div>
          )}

          {!plan && !loading && (
            <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-12 text-center">
              <Sparkles className="mx-auto h-10 w-10 text-teal-500 mb-3" />
              <h2 className="text-xl font-extrabold text-navy-900">Your Personalized Itinerary Awaits</h2>
              <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">
                Choose your starting city, Karnataka destination, dates, and budget on the left, then click{' '}
                <span className="font-semibold text-navy-900">Generate My AI Travel Plan</span>.
              </p>
            </div>
          )}

          {loading && (
            <div className="rounded-3xl border border-slate-200 bg-white p-12 text-center shadow-card">
              <Loader2 className="mx-auto h-10 w-10 animate-spin text-teal-600 mb-4" />
              <h3 className="text-lg font-bold text-navy-900">Running 6-Agent LangGraph Pipeline...</h3>
              <p className="mt-1 text-xs text-slate-500">
                Querying FAISS RAG tourism index, Open-Meteo live weather, OSRM/route distances &amp; INR budget optimizer.
              </p>
            </div>
          )}

          {plan && !loading && (
            <>
              {/* Summary Bar & Action Buttons */}
              <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="rounded-full bg-teal-50 px-3 py-1 text-[11px] font-bold text-teal-700 border border-teal-100">
                        {plan.ai_mode === 'langgraph_gemini_rag'
                          ? 'Gemini + LangGraph RAG'
                          : 'LangGraph RAG + Live APIs'}
                      </span>
                      <span className="text-xs font-semibold text-slate-500">
                        {plan.num_days} Days · {numTravellers} Travellers
                      </span>
                    </div>
                    <h2 className="mt-2 text-2xl font-extrabold text-navy-900">
                      {startingLocation} → {plan.destination_name}
                    </h2>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => generatePlan()}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
                    >
                      <RefreshCw className="h-3.5 w-3.5" />
                      Regenerate
                    </button>
                    <button
                      onClick={handleSaveTrip}
                      disabled={saving}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-navy-900 px-4 py-2 text-xs font-bold text-white hover:bg-navy-800 disabled:opacity-60"
                    >
                      {saving ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <BookmarkPlus className="h-3.5 w-3.5" />}
                      Save Trip
                    </button>
                    <button
                      onClick={() => navigate(`/budget?destination=${encodeURIComponent(plan.destination_name)}`)}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-teal-50 border border-teal-200 px-3.5 py-2 text-xs font-bold text-teal-800 hover:bg-teal-100"
                    >
                      <Wallet className="h-3.5 w-3.5" />
                      Budget Chart
                    </button>
                    <button
                      onClick={() => navigate(`/map?destination=${plan.destination_id || ''}`)}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-sky-50 border border-sky-200 px-3.5 py-2 text-xs font-bold text-sky-800 hover:bg-sky-100"
                    >
                      <Map className="h-3.5 w-3.5" />
                      Map View
                    </button>
                  </div>
                </div>

                {/* Weather + Route + Budget Quick Metrics */}
                <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-3">
                  <div className="rounded-2xl bg-slate-50 p-3.5 border border-slate-100">
                    <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase text-sky-700">
                      <CloudSun className="h-3.5 w-3.5" /> Weather Forecast
                    </div>
                    <p className="mt-1 text-xs font-semibold text-navy-900">
                      {plan.weather_summary?.current
                        ? `${plan.weather_summary.current.temperature_c}°C · ${plan.weather_summary.current.condition}`
                        : 'Open-Meteo unavailable'}
                    </p>
                    <p className="mt-0.5 text-[11px] text-slate-500 line-clamp-2">
                      {plan.weather_summary?.advisory}
                    </p>
                  </div>

                  <div className="rounded-2xl bg-slate-50 p-3.5 border border-slate-100">
                    <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase text-teal-700">
                      <Route className="h-3.5 w-3.5" /> One-Way Route
                    </div>
                    <p className="mt-1 text-sm font-extrabold text-navy-900">
                      {plan.route_summary.distance_km} km · ~{Math.round(plan.route_summary.duration_minutes / 60)}h{' '}
                      {plan.route_summary.duration_minutes % 60}m
                    </p>
                    <p className="mt-0.5 text-[11px] text-slate-500">{plan.route_summary.provider}</p>
                  </div>

                  <div className="rounded-2xl bg-slate-50 p-3.5 border border-slate-100">
                    <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase text-emerald-700">
                      <IndianRupee className="h-3.5 w-3.5" /> Estimated Total
                    </div>
                    <p className="mt-1 text-sm font-extrabold text-navy-900">
                      ₹{plan.budget.total_estimated_inr.toLocaleString()} (₹{plan.budget.per_person_inr.toLocaleString()}/person)
                    </p>
                    <p className="mt-0.5 text-[11px] text-slate-500 line-clamp-2">{plan.budget.notes}</p>
                  </div>
                </div>

                {/* Multi-Agent Execution Trace */}
                <div className="mt-4 rounded-2xl bg-slate-50/80 p-3.5 border border-slate-100">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">
                    LangGraph Multi-Agent Execution Trace
                  </p>
                  <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                    {plan.agent_trace.map((t, idx) => (
                      <div key={idx} className="rounded-xl bg-white px-3 py-2 text-[11px] border border-slate-100">
                        <span className="font-bold text-teal-700">{t.agent}:</span>{' '}
                        <span className="text-slate-600">{t.summary}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Day-Wise Itinerary Cards */}
              <div className="space-y-4">
                {plan.itinerary_days.map((day) => {
                  const isEditing = editingDay === day.day_number;
                  return (
                    <div
                      key={day.day_number}
                      className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card transition hover:shadow-soft"
                    >
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
                        <div className="flex items-center gap-3">
                          <span className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-teal-600 to-sky-600 text-sm font-extrabold text-white">
                            D{day.day_number}
                          </span>
                          <div>
                            {isEditing ? (
                              <input
                                type="text"
                                value={day.title}
                                onChange={(e) => handleUpdateDayField(day.day_number, 'title', e.target.value)}
                                className="rounded-lg border border-teal-300 px-2.5 py-1 text-sm font-bold text-navy-900 focus:outline-none"
                              />
                            ) : (
                              <h3 className="text-lg font-extrabold text-navy-900">{day.title}</h3>
                            )}
                            <div className="mt-0.5 flex flex-wrap gap-3 text-xs text-slate-500">
                              <span className="flex items-center gap-1">
                                <Clock className="h-3.5 w-3.5 text-teal-600" />
                                {day.suggested_visit_duration}
                              </span>
                              <span>Distance: {day.estimated_distance_km} km</span>
                              <span>Travel time: ~{day.travel_time_minutes} mins</span>
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center gap-3">
                          <div className="rounded-xl bg-teal-50 px-3 py-1.5 text-xs font-bold text-teal-800">
                            Est. ₹{day.estimated_expenses_inr.toLocaleString()}
                          </div>
                          <button
                            onClick={() => setEditingDay(isEditing ? null : day.day_number)}
                            className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50"
                          >
                            <Edit3 className="h-3.5 w-3.5" />
                            {isEditing ? 'Done' : 'Edit'}
                          </button>
                        </div>
                      </div>

                      {day.weather_note && (
                        <div className="mt-3 rounded-xl bg-sky-50/70 px-3.5 py-2 text-xs text-sky-900 border border-sky-100">
                          <span className="font-bold">Weather Note:</span> {day.weather_note}
                        </div>
                      )}

                      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
                        <div>
                          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                            Places to Visit
                          </h4>
                          <div className="space-y-2">
                            {day.places_to_visit.map((p, i) => (
                              <div key={i} className="rounded-xl bg-slate-50 p-3 text-xs border border-slate-100">
                                <div className="flex justify-between font-bold text-navy-900">
                                  <span className="flex items-center gap-1.5">
                                    <MapPin className="h-3.5 w-3.5 text-teal-600" />
                                    {p.name}
                                  </span>
                                  <span className="text-slate-500">{p.duration_hours} hrs</span>
                                </div>
                                {p.notes && <p className="mt-1 text-slate-600">{p.notes}</p>}
                              </div>
                            ))}
                          </div>
                        </div>

                        <div>
                          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                            Suggested Activities
                          </h4>
                          {isEditing ? (
                            <textarea
                              rows={5}
                              value={day.suggested_activities.join('\n')}
                              onChange={(e) =>
                                handleUpdateDayField(
                                  day.day_number,
                                  'suggested_activities',
                                  e.target.value.split('\n').filter(Boolean)
                                )
                              }
                              className="w-full rounded-xl border border-teal-300 p-3 text-xs text-slate-700 focus:outline-none"
                            />
                          ) : (
                            <ul className="space-y-2">
                              {day.suggested_activities.map((act, i) => (
                                <li
                                  key={i}
                                  className="flex items-start gap-2 rounded-xl bg-slate-50 px-3 py-2 text-xs text-slate-700 border border-slate-100"
                                >
                                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-teal-500" />
                                  <span>{act}</span>
                                </li>
                              ))}
                            </ul>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
