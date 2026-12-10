import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  BookmarkCheck,
  Calendar,
  Check,
  Edit3,
  Loader2,
  MapPin,
  Plus,
  Share2,
  Sparkles,
  Trash2,
  Users,
  X,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';
import { useAuth } from '../context/AuthContext';
import type { SavedTrip } from '../types';

export function MyTripsPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { user, setAuthModalOpen } = useAuth();

  const [trips, setTrips] = useState<SavedTrip[]>([]);
  const [selectedTrip, setSelectedTrip] = useState<SavedTrip | null>(null);
  const [sharedTrip, setSharedTrip] = useState<SavedTrip | null>(null);
  const [editingTitle, setEditingTitle] = useState('');
  const [editingBudget, setEditingBudget] = useState(0);
  const [isEditing, setIsEditing] = useState(false);

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [error, setError] = useState('');

  const shareParam = searchParams.get('share');

  useEffect(() => {
    if (shareParam) {
      api
        .get<SavedTrip>(`/api/trips/share/${shareParam}`)
        .then((res) => setSharedTrip(res.data))
        .catch((err) => setError(getApiErrorMessage(err)));
    } else {
      setSharedTrip(null);
    }
  }, [shareParam]);

  const loadTrips = async () => {
    if (!user) return;
    setLoading(true);
    setError('');
    try {
      const res = await api.get<SavedTrip[]>('/api/trips');
      setTrips(res.data);
      if (res.data.length > 0 && !selectedTrip) {
        setSelectedTrip(res.data[0]);
      }
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTrips();
  }, [user]);

  const startEdit = (trip: SavedTrip) => {
    setEditingTitle(trip.title);
    setEditingBudget(trip.total_budget_inr);
    setIsEditing(true);
  };

  const saveEdit = async () => {
    if (!selectedTrip) return;
    setSaving(true);
    setError('');
    try {
      const res = await api.put<SavedTrip>(`/api/trips/${selectedTrip.id}`, {
        title: editingTitle,
        total_budget_inr: editingBudget,
      });
      setTrips((prev) => prev.map((t) => (t.id === res.data.id ? res.data : t)));
      setSelectedTrip(res.data);
      setIsEditing(false);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const deleteTrip = async (id: number) => {
    setError('');
    try {
      await api.delete(`/api/trips/${id}`);
      const remaining = trips.filter((t) => t.id !== id);
      setTrips(remaining);
      if (selectedTrip?.id === id) {
        setSelectedTrip(remaining[0] || null);
      }
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const shareTrip = async (trip: SavedTrip) => {
    const shareUrl = `${window.location.origin}/my-trips?share=${trip.share_token}`;
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopiedId(trip.id);
      setTimeout(() => setCopiedId(null), 2500);
    } catch {
      window.prompt('Copy this shareable itinerary link:', shareUrl);
    }
  };

  if (sharedTrip) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <span className="rounded-full bg-teal-50 px-3 py-1 text-xs font-bold text-teal-700 border border-teal-200">
              Shared TravelMate AI Itinerary
            </span>
            <h1 className="mt-2 text-3xl font-extrabold text-navy-900">{sharedTrip.title}</h1>
            <p className="mt-1 text-sm text-slate-600">
              {sharedTrip.starting_location} → {sharedTrip.destination_name} · {sharedTrip.num_days} Days ·{' '}
              {sharedTrip.num_travellers} Travellers · Budget ₹{sharedTrip.total_budget_inr.toLocaleString()}
            </p>
          </div>
          <button
            onClick={() => navigate('/my-trips')}
            className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-navy-900"
          >
            Back to My Trips
          </button>
        </div>

        <div className="space-y-4">
          {sharedTrip.itineraries.map((day) => (
            <div key={day.day_number} className="rounded-3xl border border-slate-200 bg-white p-6 shadow-card">
              <div className="flex justify-between font-bold text-navy-900 mb-2">
                <span>Day {day.day_number}: {day.title}</span>
                <span className="text-teal-700">₹{day.estimated_expenses_inr.toLocaleString()}</span>
              </div>
              <ul className="space-y-1.5 text-xs text-slate-600">
                {day.suggested_activities.map((a, idx) => (
                  <li key={idx}>• {a}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-teal-600">Saved Itineraries</span>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">My Trips</h1>
          <p className="mt-1 text-sm text-slate-600">
            View, edit, share, or manage your persisted Karnataka and India travel plans.
          </p>
        </div>

        <button
          onClick={() => navigate('/planner')}
          className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-teal-600 to-sky-600 px-5 py-3 text-xs font-bold text-white shadow-md hover:opacity-95"
        >
          <Plus className="h-4 w-4" />
          Plan New Trip
        </button>
      </div>

      {error && <div className="mb-4 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}

      {!user ? (
        <div className="rounded-3xl border border-slate-200 bg-white p-12 text-center shadow-card">
          <BookmarkCheck className="mx-auto h-10 w-10 text-teal-600 mb-3" />
          <h2 className="text-xl font-extrabold text-navy-900">Sign in to view your saved trips</h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">
            Your itineraries, budgets, and shareable links are securely isolated to your account in the database.
          </p>
          <button
            onClick={() => setAuthModalOpen(true)}
            className="mt-5 inline-flex items-center gap-2 rounded-2xl bg-navy-900 px-6 py-3 text-sm font-bold text-white hover:bg-navy-800"
          >
            <Sparkles className="h-4 w-4 text-sky-400" />
            Sign In / Use Demo Account
          </button>
        </div>
      ) : loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
        </div>
      ) : trips.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <BookmarkCheck className="mx-auto h-10 w-10 text-slate-300 mb-3" />
          <h2 className="text-lg font-extrabold text-navy-900">No saved trips yet</h2>
          <p className="mt-1 text-sm text-slate-500">
            Generate an itinerary in the AI Travel Planner and click &ldquo;Save Trip&rdquo; to store it here.
          </p>
          <button
            onClick={() => navigate('/planner')}
            className="mt-4 rounded-xl bg-teal-600 px-5 py-2.5 text-xs font-bold text-white"
          >
            Go to AI Planner
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 items-start">
          {/* Trip List */}
          <div className="lg:col-span-4 space-y-3">
            {trips.map((t) => {
              const active = selectedTrip?.id === t.id;
              return (
                <div
                  key={t.id}
                  onClick={() => {
                    setSelectedTrip(t);
                    setIsEditing(false);
                  }}
                  className={`cursor-pointer rounded-2xl border p-4 transition ${
                    active
                      ? 'border-teal-500 bg-white shadow-soft'
                      : 'border-slate-200 bg-white/80 hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="text-sm font-extrabold text-navy-900">{t.title}</h3>
                    <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-[10px] font-bold text-teal-700">
                      {t.num_days}D
                    </span>
                  </div>
                  <p className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                    <MapPin className="h-3.5 w-3.5 text-teal-600" />
                    {t.starting_location} → {t.destination_name}
                  </p>
                  <div className="mt-3 flex items-center justify-between text-xs">
                    <span className="text-slate-500">{t.departure_date}</span>
                    <span className="font-bold text-navy-900">₹{t.total_budget_inr.toLocaleString()}</span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Selected Trip Detail */}
          {selectedTrip && (
            <div className="lg:col-span-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-card space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 border-b border-slate-100 pb-5">
                <div className="flex-1">
                  {isEditing ? (
                    <div className="space-y-3 max-w-md">
                      <div>
                        <label className="block text-xs font-bold text-slate-500 mb-1">Trip Title</label>
                        <input
                          type="text"
                          value={editingTitle}
                          onChange={(e) => setEditingTitle(e.target.value)}
                          className="w-full rounded-xl border border-teal-300 px-3 py-2 text-sm font-bold"
                        />
                      </div>
                      <div>
                        <label className="block text-xs font-bold text-slate-500 mb-1">Budget (INR)</label>
                        <input
                          type="number"
                          value={editingBudget}
                          onChange={(e) => setEditingBudget(Number(e.target.value))}
                          className="w-full rounded-xl border border-teal-300 px-3 py-2 text-sm font-bold"
                        />
                      </div>
                      <div className="flex gap-2">
                        <button
                          onClick={saveEdit}
                          disabled={saving}
                          className="rounded-xl bg-teal-600 px-4 py-2 text-xs font-bold text-white"
                        >
                          {saving ? 'Saving...' : 'Save Changes'}
                        </button>
                        <button
                          onClick={() => setIsEditing(false)}
                          className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-bold text-slate-600"
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <h2 className="text-2xl font-extrabold text-navy-900">{selectedTrip.title}</h2>
                      <div className="mt-2 flex flex-wrap gap-4 text-xs font-medium text-slate-600">
                        <span className="flex items-center gap-1">
                          <MapPin className="h-3.5 w-3.5 text-teal-600" />
                          {selectedTrip.starting_location} → {selectedTrip.destination_name}
                        </span>
                        <span className="flex items-center gap-1">
                          <Calendar className="h-3.5 w-3.5 text-sky-600" />
                          {selectedTrip.departure_date} to {selectedTrip.return_date}
                        </span>
                        <span className="flex items-center gap-1">
                          <Users className="h-3.5 w-3.5 text-teal-600" />
                          {selectedTrip.num_travellers} Travellers ({selectedTrip.travel_type})
                        </span>
                      </div>
                    </>
                  )}
                </div>

                {!isEditing && (
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => startEdit(selectedTrip)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
                    >
                      <Edit3 className="h-3.5 w-3.5" /> Edit
                    </button>
                    <button
                      onClick={() => shareTrip(selectedTrip)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-sky-200 bg-sky-50 px-3.5 py-2 text-xs font-bold text-sky-800 hover:bg-sky-100"
                    >
                      {copiedId === selectedTrip.id ? (
                        <>
                          <Check className="h-3.5 w-3.5" /> Copied Link
                        </>
                      ) : (
                        <>
                          <Share2 className="h-3.5 w-3.5" /> Share
                        </>
                      )}
                    </button>
                    <button
                      onClick={() => deleteTrip(selectedTrip.id)}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 bg-red-50 px-3.5 py-2 text-xs font-bold text-red-700 hover:bg-red-100"
                    >
                      <Trash2 className="h-3.5 w-3.5" /> Delete
                    </button>
                  </div>
                )}
              </div>

              {selectedTrip.budget && (
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 rounded-2xl bg-slate-50 p-4 border border-slate-100 text-xs">
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Target Budget</span>
                    <p className="font-extrabold text-navy-900">
                      ₹{selectedTrip.budget.total_budget_inr.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Est. Total</span>
                    <p className="font-extrabold text-teal-700">
                      ₹{selectedTrip.budget.total_estimated_inr.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Per Person</span>
                    <p className="font-extrabold text-sky-700">
                      ₹{selectedTrip.budget.per_person_inr.toLocaleString()}
                    </p>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Remaining</span>
                    <p className="font-extrabold text-emerald-700">
                      ₹{selectedTrip.budget.remaining_inr.toLocaleString()}
                    </p>
                  </div>
                </div>
              )}

              <div className="space-y-4">
                {selectedTrip.itineraries.map((day) => (
                  <div key={day.day_number} className="rounded-2xl border border-slate-200 p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                      <h3 className="text-sm font-extrabold text-navy-900">
                        Day {day.day_number}: {day.title}
                      </h3>
                      <span className="text-xs font-bold text-teal-700">
                        Est. ₹{day.estimated_expenses_inr.toLocaleString()}
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mb-2">
                      {day.suggested_visit_duration} · {day.estimated_distance_km} km · ~{day.travel_time_minutes} mins
                    </p>
                    <ul className="space-y-1 text-xs text-slate-700">
                      {day.suggested_activities.map((act, i) => (
                        <li key={i}>• {act}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
