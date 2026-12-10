import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  Calendar,
  Clock,
  CloudSun,
  Compass,
  Hotel as HotelIcon,
  IndianRupee,
  Loader2,
  MapPin,
  Search,
  Star,
  Utensils,
  X,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import type { DestinationDetail, DestinationSummary, WeatherSummary } from '../types';
import { DestinationImage } from '../components/DestinationImage';

const CATEGORIES = [
  'All',
  'Mountains',
  'Beaches',
  'Waterfalls',
  'Historical places',
  'Adventure',
  'Wildlife',
  'Religious tourism',
];

export function ExplorePage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All');
  const [regionScope, setRegionScope] = useState<'karnataka' | 'all'>('karnataka');
  const [destinations, setDestinations] = useState<DestinationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [selectedDetail, setSelectedDetail] = useState<DestinationDetail | null>(null);
  const [detailWeather, setDetailWeather] = useState<WeatherSummary | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const loadDestinations = async () => {
    setLoading(true);
    setError('');
    try {
      const params = new URLSearchParams();
      if (search.trim()) params.set('q', search.trim());
      if (category !== 'All') params.set('category', category);
      params.set('region_scope', regionScope);
      const res = await api.get<DestinationSummary[]>(`/api/destinations?${params.toString()}`);
      setDestinations(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDestinations();
  }, [category, regionScope]);

  useEffect(() => {
    const highlight = searchParams.get('highlight');
    if (highlight) {
      openDetails(highlight);
    }
  }, [searchParams]);

  const openDetails = async (slugOrId: string | number) => {
    setDetailLoading(true);
    setDetailWeather(null);
    try {
      const [detailRes, weatherRes] = await Promise.all([
        api.get<DestinationDetail>(`/api/destinations/${slugOrId}`),
        api.get<WeatherSummary>(`/api/destinations/${slugOrId}/weather`),
      ]);
      setSelectedDetail(detailRes.data);
      setDetailWeather(weatherRes.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setDetailLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header & Search */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-teal-600">Destination Discovery</span>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">Explore Karnataka &amp; Beyond</h1>
          <p className="mt-1 text-sm text-slate-600">
            Browse curated hill stations, UNESCO heritage sites, coastal retreats, waterfalls, and wildlife hubs.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl bg-white p-1 border border-slate-200 shadow-sm self-start">
          <button
            onClick={() => setRegionScope('karnataka')}
            className={`rounded-lg px-3.5 py-1.5 text-xs font-bold transition ${
              regionScope === 'karnataka' ? 'bg-teal-600 text-white' : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            Karnataka Focus (10)
          </button>
          <button
            onClick={() => setRegionScope('all')}
            className={`rounded-lg px-3.5 py-1.5 text-xs font-bold transition ${
              regionScope === 'all' ? 'bg-teal-600 text-white' : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            All India Expansion
          </button>
        </div>
      </div>

      {/* Search + Category Pills */}
      <div className="rounded-3xl border border-slate-200 bg-white p-4 shadow-card mb-8 space-y-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadDestinations();
          }}
          className="flex flex-col sm:flex-row gap-3"
        >
          <div className="relative flex-1">
            <Search className="absolute left-4 top-3.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search destinations (e.g., Hampi, Coorg, waterfalls, beach, coffee)..."
              className="w-full rounded-2xl border border-slate-200 bg-slate-50 py-3 pl-11 pr-4 text-sm font-medium focus:border-teal-500 focus:bg-white focus:outline-none"
            />
          </div>
          <button
            type="submit"
            className="rounded-2xl bg-navy-900 px-6 py-3 text-sm font-bold text-white hover:bg-navy-800 transition"
          >
            Search
          </button>
        </form>

        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`rounded-full px-4 py-1.5 text-xs font-semibold transition ${
                category === cat
                  ? 'bg-gradient-to-r from-teal-600 to-sky-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="mb-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
      )}

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500">
          <Loader2 className="h-8 w-8 animate-spin text-teal-600 mb-3" />
          <p className="text-sm font-medium">Loading destinations...</p>
        </div>
      ) : destinations.length === 0 ? (
        <div className="rounded-3xl border border-slate-200 bg-white p-12 text-center">
          <Compass className="mx-auto h-10 w-10 text-slate-300 mb-3" />
          <h3 className="text-lg font-bold text-navy-900">No matching destinations found</h3>
          <p className="mt-1 text-sm text-slate-500">Try clearing your search or switching category filters.</p>
          <button
            onClick={() => {
              setSearch('');
              setCategory('All');
            }}
            className="mt-4 rounded-xl bg-teal-600 px-5 py-2 text-xs font-bold text-white"
          >
            Reset Filters
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {destinations.map((dest) => (
            <div
              key={dest.id}
              className="group flex flex-col overflow-hidden rounded-3xl border border-slate-200/80 bg-white shadow-card transition duration-300 hover:-translate-y-1 hover:shadow-soft"
            >
              <div className="relative h-56 overflow-hidden">
                <DestinationImage
                  src={dest.image_url}
                  alt={dest.name}
                  className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
                />
                <div className="absolute top-3 left-3 flex flex-wrap gap-1.5">
                  {dest.tags.slice(0, 2).map((tag) => (
                    <span
                      key={tag}
                      className="rounded-full bg-white/90 px-3 py-1 text-[11px] font-bold text-navy-900 backdrop-blur-sm"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
                <div className="absolute top-3 right-3 flex items-center gap-1 rounded-full bg-navy-900/80 px-2.5 py-1 text-xs font-bold text-white">
                  <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                  {dest.rating}
                </div>
              </div>

              <div className="flex flex-1 flex-col p-6">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h2 className="text-xl font-extrabold text-navy-900">{dest.name}</h2>
                    <p className="mt-0.5 flex items-center gap-1 text-xs font-medium text-slate-500">
                      <MapPin className="h-3.5 w-3.5 text-teal-600" />
                      {dest.location_label}
                    </p>
                  </div>
                </div>

                <p className="mt-3 flex-1 text-sm leading-relaxed text-slate-600">{dest.short_description}</p>

                <div className="mt-5 grid grid-cols-2 gap-3 rounded-2xl bg-slate-50 p-3 text-xs border border-slate-100">
                  <div>
                    <span className="block text-[10px] font-bold uppercase text-slate-400">Best Time</span>
                    <span className="mt-0.5 flex items-center gap-1 font-semibold text-navy-900">
                      <Calendar className="h-3.5 w-3.5 text-sky-600" />
                      {dest.best_time_to_visit}
                    </span>
                  </div>
                  <div>
                    <span className="block text-[10px] font-bold uppercase text-slate-400">Est. Budget</span>
                    <span className="mt-0.5 flex items-center gap-1 font-bold text-teal-700">
                      <IndianRupee className="h-3.5 w-3.5" />
                      {dest.estimated_budget_inr.toLocaleString()} / person
                    </span>
                  </div>
                </div>

                <div className="mt-5 flex gap-2.5">
                  <button
                    onClick={() => openDetails(dest.slug)}
                    className="flex-1 rounded-xl bg-navy-900 py-2.5 text-xs font-bold text-white hover:bg-navy-800 transition"
                  >
                    View Details
                  </button>
                  <button
                    onClick={() => navigate(`/planner?destination=${encodeURIComponent(dest.name)}`)}
                    className="rounded-xl border border-teal-200 bg-teal-50 px-4 py-2.5 text-xs font-bold text-teal-800 hover:bg-teal-100 transition"
                  >
                    Plan Trip
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Destination Details Modal */}
      {(selectedDetail || detailLoading) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm">
          <div className="relative max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-3xl bg-white shadow-2xl">
            <button
              onClick={() => setSelectedDetail(null)}
              className="sticky float-right right-5 top-5 z-10 m-4 rounded-full bg-white/90 p-2 text-slate-700 shadow-md hover:bg-white"
              aria-label="Close details"
            >
              <X className="h-5 w-5" />
            </button>

            {detailLoading && !selectedDetail ? (
              <div className="flex items-center justify-center py-24">
                <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
              </div>
            ) : (
              selectedDetail && (
                <div>
                  <div className="relative h-64 sm:h-80">
                    <DestinationImage
                      src={selectedDetail.image_url}
                      alt={selectedDetail.name}
                      className="h-full w-full object-cover"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-navy-900 via-navy-900/30 to-transparent" />
                    <div className="absolute bottom-6 left-6 right-6 text-white">
                      <div className="flex flex-wrap gap-1.5 mb-2">
                        {selectedDetail.tags.map((t) => (
                          <span key={t} className="rounded-full bg-white/20 px-3 py-0.5 text-xs font-semibold backdrop-blur-sm">
                            {t}
                          </span>
                        ))}
                      </div>
                      <h2 className="text-3xl font-extrabold">{selectedDetail.name}</h2>
                      <p className="text-sm text-slate-200">{selectedDetail.location_label}</p>
                    </div>
                  </div>

                  <div className="p-6 sm:p-8 space-y-8">
                    {/* Overview & Live Weather */}
                    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                      <div className="lg:col-span-2 space-y-4">
                        <div>
                          <h3 className="text-base font-bold text-navy-900">Overview</h3>
                          <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{selectedDetail.overview}</p>
                        </div>
                        <div>
                          <h3 className="text-base font-bold text-navy-900">History &amp; Heritage</h3>
                          <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{selectedDetail.history}</p>
                        </div>
                      </div>

                      <div className="rounded-2xl border border-sky-100 bg-gradient-to-br from-sky-50 to-teal-50/70 p-5">
                        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-sky-700">
                          <CloudSun className="h-4 w-4" />
                          Live Weather (Open-Meteo)
                        </div>
                        {detailWeather?.status === 'live' && detailWeather.current ? (
                          <div className="mt-3 space-y-2">
                            <div className="text-3xl font-extrabold text-navy-900">
                              {detailWeather.current.temperature_c}°C
                            </div>
                            <p className="text-xs font-semibold text-teal-800">{detailWeather.current.condition}</p>
                            <p className="text-xs text-slate-600">
                              Humidity: {detailWeather.current.humidity_percent}% · Wind:{' '}
                              {detailWeather.current.wind_speed_kmh} km/h
                            </p>
                            <p className="mt-2 rounded-xl bg-white/80 p-2.5 text-[11px] text-slate-600">
                              {detailWeather.advisory}
                            </p>
                          </div>
                        ) : (
                          <p className="mt-3 text-xs text-slate-600">
                            {detailWeather?.advisory || 'Weather service unavailable.'}
                          </p>
                        )}
                      </div>
                    </div>

                    {/* Attractions */}
                    <div>
                      <h3 className="text-lg font-extrabold text-navy-900 mb-3">Top Attractions</h3>
                      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                        {selectedDetail.attractions.map((a) => (
                          <div key={a.id} className="rounded-2xl border border-slate-200 bg-slate-50/70 p-4">
                            <div className="flex items-start justify-between gap-2">
                              <h4 className="font-bold text-sm text-navy-900">{a.name}</h4>
                              <span className="rounded-full bg-teal-100 px-2.5 py-0.5 text-[10px] font-bold text-teal-800">
                                {a.category}
                              </span>
                            </div>
                            <p className="mt-1.5 text-xs text-slate-600">{a.description}</p>
                            <div className="mt-3 flex flex-wrap gap-3 text-[11px] font-medium text-slate-500">
                              <span className="flex items-center gap-1">
                                <Clock className="h-3 w-3" /> {a.visit_duration_hours} hrs
                              </span>
                              <span>Entry: ₹{a.entry_fee_inr}</span>
                              <span>{a.timings}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Reference Hotels & Restaurants */}
                    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
                      <div>
                        <h3 className="flex items-center gap-2 text-base font-extrabold text-navy-900 mb-3">
                          <HotelIcon className="h-4 w-4 text-teal-600" />
                          Reference Stays
                        </h3>
                        <div className="space-y-3">
                          {selectedDetail.hotels.map((h) => (
                            <div key={h.id} className="rounded-2xl border border-slate-200 p-3.5 text-xs">
                              <div className="flex justify-between font-bold text-navy-900">
                                <span>{h.name}</span>
                                <span className="text-teal-700">~₹{h.approx_price_per_night_inr}/night</span>
                              </div>
                              <p className="mt-1 text-slate-500">{h.address}</p>
                              <p className="mt-1 text-[10px] text-amber-700">{h.note}</p>
                            </div>
                          ))}
                        </div>
                      </div>

                      <div>
                        <h3 className="flex items-center gap-2 text-base font-extrabold text-navy-900 mb-3">
                          <Utensils className="h-4 w-4 text-sky-600" />
                          Local Restaurants
                        </h3>
                        <div className="space-y-3">
                          {selectedDetail.restaurants.map((r) => (
                            <div key={r.id} className="rounded-2xl border border-slate-200 p-3.5 text-xs">
                              <div className="flex justify-between font-bold text-navy-900">
                                <span>{r.name}</span>
                                <span className="text-sky-700">~₹{r.avg_cost_for_two_inr} for two</span>
                              </div>
                              <p className="mt-1 text-slate-600">
                                {r.cuisine} · Try: <span className="font-semibold">{r.specialty_dish}</span>
                              </p>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-3 border-t border-slate-100 pt-5">
                      <button
                        onClick={() => navigate(`/planner?destination=${encodeURIComponent(selectedDetail.name)}`)}
                        className="rounded-2xl bg-gradient-to-r from-teal-600 to-sky-600 px-6 py-3 text-sm font-bold text-white shadow-md hover:opacity-95"
                      >
                        Plan AI Itinerary for {selectedDetail.name}
                      </button>
                      <button
                        onClick={() => navigate(`/map?destination=${selectedDetail.id}`)}
                        className="rounded-2xl border border-slate-200 bg-white px-5 py-3 text-sm font-bold text-navy-900 hover:bg-slate-50"
                      >
                        View on Interactive Map
                      </button>
                    </div>
                  </div>
                </div>
              )
            )}
          </div>
        </div>
      )}
    </div>
  );
}
