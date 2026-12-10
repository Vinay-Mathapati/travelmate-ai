import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { MapContainer, Marker, Polyline, Popup, TileLayer, useMap } from 'react-leaflet';
import L from 'leaflet';
import {
  CheckSquare,
  Hotel,
  Loader2,
  MapPin,
  Navigation,
  Route,
  Square,
  Utensils,
} from 'lucide-react';
import { api, getApiErrorMessage } from '../lib/api';

// Fix default Leaflet marker icons in Vite
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

function createColoredIcon(color: string) {
  return L.divIcon({
    className: 'custom-pin',
    html: `<div style="width:16px;height:16px;border-radius:9999px;background:${color};border:3px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.35);"></div>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
  });
}

const destIcon = createColoredIcon('#0D9488');
const attrIcon = createColoredIcon('#0EA5E9');
const hotelIcon = createColoredIcon('#6366F1');
const restIcon = createColoredIcon('#F59E0B');

function MapRecenter({ center }: { center: [number, number] }) {
  const map = useMap();
  useEffect(() => {
    map.setView(center, map.getZoom(), { animate: true });
  }, [center, map]);
  return null;
}

interface PlaceData {
  google_maps_configured: boolean;
  destinations: any[];
  attractions: any[];
  hotels: any[];
  restaurants: any[];
  origin_hubs: any[];
}

export function MapPage() {
  const [searchParams] = useSearchParams();
  const [places, setPlaces] = useState<PlaceData | null>(null);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [originHub, setOriginHub] = useState('Bengaluru');
  const [showAttractions, setShowAttractions] = useState(true);
  const [showHotels, setShowHotels] = useState(true);
  const [showRestaurants, setShowRestaurants] = useState(true);

  const [routeResult, setRouteResult] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [routing, setRouting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setLoading(true);
    api
      .get<PlaceData>('/api/maps/places')
      .then((res) => {
        setPlaces(res.data);
        const paramDest = Number(searchParams.get('destination'));
        if (paramDest && res.data.destinations.some((d) => d.id === paramDest)) {
          setSelectedIds([paramDest]);
        } else if (res.data.destinations.length >= 2) {
          setSelectedIds([res.data.destinations[0].id, res.data.destinations[1].id]);
        }
      })
      .catch((err) => setError(getApiErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  const toggleDest = (id: number) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const calculateRoute = async () => {
    if (!places || selectedIds.length === 0) return;
    setRouting(true);
    setError('');
    try {
      const origin = places.origin_hubs.find((o) => o.name === originHub) || places.origin_hubs[0];
      const selectedDests = selectedIds
        .map((id) => places.destinations.find((d) => d.id === id))
        .filter(Boolean);
      const waypoints = [
        { name: origin.name, lat: origin.lat, lng: origin.lng },
        ...selectedDests.map((d) => ({ name: d.name, lat: d.lat, lng: d.lng })),
      ];
      const res = await api.post('/api/maps/route', { waypoints });
      setRouteResult(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setRouting(false);
    }
  };

  useEffect(() => {
    if (places && selectedIds.length > 0) {
      calculateRoute();
    } else {
      setRouteResult(null);
    }
  }, [places, selectedIds, originHub]);

  const activeDestFilter = selectedIds.length > 0 ? new Set(selectedIds) : null;
  const visibleAttractions =
    places?.attractions.filter((a) => !activeDestFilter || activeDestFilter.has(a.destination_id)) || [];
  const visibleHotels =
    places?.hotels.filter((h) => !activeDestFilter || activeDestFilter.has(h.destination_id)) || [];
  const visibleRestaurants =
    places?.restaurants.filter((r) => !activeDestFilter || activeDestFilter.has(r.destination_id)) || [];

  const firstSelected = places?.destinations.find((d) => d.id === selectedIds[0]);
  const center: [number, number] = firstSelected ? [firstSelected.lat, firstSelected.lng] : [13.5, 75.8];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-teal-600">
            Geographic Route &amp; POI Explorer
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-navy-900">Interactive Travel Map</h1>
          <p className="mt-1 text-sm text-slate-600">
            Select multiple Karnataka destinations to visualize your multi-stop circuit, hotels, restaurants, and
            attractions.
          </p>
        </div>

        <div className="flex flex-wrap gap-2 text-xs">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1.5 border border-slate-200 font-semibold">
            <span className="h-2.5 w-2.5 rounded-full bg-teal-600" /> Destinations
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1.5 border border-slate-200 font-semibold">
            <span className="h-2.5 w-2.5 rounded-full bg-sky-500" /> Attractions
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1.5 border border-slate-200 font-semibold">
            <span className="h-2.5 w-2.5 rounded-full bg-indigo-500" /> Hotels
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1.5 border border-slate-200 font-semibold">
            <span className="h-2.5 w-2.5 rounded-full bg-amber-500" /> Restaurants
          </span>
        </div>
      </div>

      {error && <div className="mb-4 rounded-2xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-700">{error}</div>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Controls Sidebar */}
        <div className="lg:col-span-4 space-y-4">
          <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-card space-y-4">
            <div>
              <label className="mb-1.5 block text-xs font-bold uppercase tracking-wider text-slate-400">
                Starting Hub
              </label>
              <select
                value={originHub}
                onChange={(e) => setOriginHub(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-semibold text-navy-900 focus:outline-none"
              >
                {(places?.origin_hubs || []).map((hub) => (
                  <option key={hub.name} value={hub.name}>
                    {hub.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Select Route Stops ({selectedIds.length})
                </label>
                {selectedIds.length > 0 && (
                  <button
                    onClick={() => setSelectedIds([])}
                    className="text-[11px] font-bold text-teal-700 hover:underline"
                  >
                    Clear Stops
                  </button>
                )}
              </div>
              <div className="max-h-56 overflow-y-auto space-y-1.5 pr-1">
                {places?.destinations.map((d) => {
                  const checked = selectedIds.includes(d.id);
                  return (
                    <button
                      key={d.id}
                      onClick={() => toggleDest(d.id)}
                      className={`flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-xs font-semibold transition border ${
                        checked
                          ? 'border-teal-300 bg-teal-50 text-teal-900'
                          : 'border-slate-100 bg-slate-50 text-slate-700 hover:bg-slate-100'
                      }`}
                    >
                      <span className="flex items-center gap-2">
                        {checked ? (
                          <CheckSquare className="h-4 w-4 text-teal-600" />
                        ) : (
                          <Square className="h-4 w-4 text-slate-400" />
                        )}
                        {d.name}
                      </span>
                      <span className="text-[10px] text-slate-500">{d.category}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Layer Toggles */}
            <div className="border-t border-slate-100 pt-3">
              <p className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Map Layers</p>
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => setShowAttractions((s) => !s)}
                  className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${
                    showAttractions ? 'bg-sky-100 text-sky-800' : 'bg-slate-100 text-slate-500'
                  }`}
                >
                  <MapPin className="h-3 w-3" /> Attractions
                </button>
                <button
                  onClick={() => setShowHotels((s) => !s)}
                  className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${
                    showHotels ? 'bg-indigo-100 text-indigo-800' : 'bg-slate-100 text-slate-500'
                  }`}
                >
                  <Hotel className="h-3 w-3" /> Hotels
                </button>
                <button
                  onClick={() => setShowRestaurants((s) => !s)}
                  className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${
                    showRestaurants ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-500'
                  }`}
                >
                  <Utensils className="h-3 w-3" /> Restaurants
                </button>
              </div>
            </div>
          </div>

          {/* Route Metrics Card */}
          <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-card">
            <div className="flex items-center justify-between mb-3">
              <h3 className="flex items-center gap-2 text-sm font-extrabold text-navy-900">
                <Route className="h-4 w-4 text-teal-600" />
                Route Summary
              </h3>
              {routing && <Loader2 className="h-4 w-4 animate-spin text-teal-600" />}
            </div>

            {routeResult && routeResult.distance_km > 0 ? (
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-3 rounded-2xl bg-slate-50 p-3 border border-slate-100">
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Total Distance</span>
                    <p className="text-lg font-extrabold text-navy-900">{routeResult.distance_km} km</p>
                  </div>
                  <div>
                    <span className="text-[10px] font-bold uppercase text-slate-400">Est. Drive Time</span>
                    <p className="text-lg font-extrabold text-teal-700">
                      {Math.floor(routeResult.duration_minutes / 60)}h {routeResult.duration_minutes % 60}m
                    </p>
                  </div>
                </div>
                <p className="text-[11px] text-slate-500">{routeResult.provider}</p>
                <div className="space-y-1.5">
                  {routeResult.legs?.map((leg: any, idx: number) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-xs border border-slate-100"
                    >
                      <span className="font-semibold text-navy-900">
                        {leg.from} → {leg.to}
                      </span>
                      <span className="text-slate-600">
                        {leg.distance_km} km · {leg.duration_minutes}m
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-500">Select at least one destination stop to compute the route.</p>
            )}
          </div>
        </div>

        {/* Leaflet Interactive Map */}
        <div className="lg:col-span-8 rounded-3xl border border-slate-200 bg-white p-3 shadow-card overflow-hidden h-[620px]">
          {loading ? (
            <div className="flex h-full items-center justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
            </div>
          ) : (
            <MapContainer center={center} zoom={7} className="h-full w-full rounded-2xl">
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              <MapRecenter center={center} />

              {routeResult?.geometry?.length > 1 && (
                <Polyline positions={routeResult.geometry} color="#0D9488" weight={4} opacity={0.85} />
              )}

              {places?.origin_hubs.map((hub) => (
                <Marker key={`hub-${hub.name}`} position={[hub.lat, hub.lng]}>
                  <Popup>
                    <div className="text-xs">
                      <p className="font-bold">{hub.name} (Origin Hub)</p>
                    </div>
                  </Popup>
                </Marker>
              ))}

              {places?.destinations.map((d) => (
                <Marker key={`dest-${d.id}`} position={[d.lat, d.lng]} icon={destIcon}>
                  <Popup>
                    <div className="text-xs space-y-1">
                      <p className="font-bold text-navy-900">{d.name}</p>
                      <p className="text-slate-600">{d.location_label}</p>
                      <p className="font-semibold text-teal-700">Est. ₹{d.estimated_budget_inr.toLocaleString()}</p>
                    </div>
                  </Popup>
                </Marker>
              ))}

              {showAttractions &&
                visibleAttractions.map((a) => (
                  <Marker key={`attr-${a.id}`} position={[a.lat, a.lng]} icon={attrIcon}>
                    <Popup>
                      <div className="text-xs space-y-0.5">
                        <p className="font-bold text-sky-700">{a.name}</p>
                        <p>{a.category} · Entry ₹{a.entry_fee_inr}</p>
                        <p className="text-slate-500">{a.timings}</p>
                      </div>
                    </Popup>
                  </Marker>
                ))}

              {showHotels &&
                visibleHotels.map((h) => (
                  <Marker key={`hotel-${h.id}`} position={[h.lat, h.lng]} icon={hotelIcon}>
                    <Popup>
                      <div className="text-xs space-y-0.5">
                        <p className="font-bold text-indigo-700">{h.name}</p>
                        <p>Ref: ~₹{h.approx_price_per_night_inr}/night ({h.tier})</p>
                      </div>
                    </Popup>
                  </Marker>
                ))}

              {showRestaurants &&
                visibleRestaurants.map((r) => (
                  <Marker key={`rest-${r.id}`} position={[r.lat, r.lng]} icon={restIcon}>
                    <Popup>
                      <div className="text-xs space-y-0.5">
                        <p className="font-bold text-amber-700">{r.name}</p>
                        <p>{r.cuisine} · {r.specialty_dish}</p>
                      </div>
                    </Popup>
                  </Marker>
                ))}
            </MapContainer>
          )}
        </div>
      </div>
    </div>
  );
}
