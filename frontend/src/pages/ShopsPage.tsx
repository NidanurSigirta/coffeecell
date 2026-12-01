import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import '../lib/leafletFix';
import { useNearbyShops } from '../hooks/useShops';
import type { ShopWithDistance } from '../api/shops';

// İstanbul semt preset'leri
const PRESETS = [
  { name: 'Taksim', lat: 41.0370, lng: 28.9850 },
  { name: 'Kadıköy', lat: 40.9887, lng: 29.0276 },
  { name: 'Beşiktaş', lat: 41.0427, lng: 29.0082 },
  { name: 'Nişantaşı', lat: 41.0505, lng: 28.9960 },
  { name: 'Bakırköy', lat: 40.9820, lng: 28.8720 },
];

// Harita merkezini programatik değiştirmek için
function MapRecenter({ lat, lng }: { lat: number; lng: number }) {
  const map = useMap();
  map.setView([lat, lng], 13);
  return null;
}

export function ShopsPage() {
  const [center, setCenter] = useState({ lat: 41.0370, lng: 28.9850 }); // Taksim
  const { data: shops, isLoading, error } = useNearbyShops(center.lat, center.lng);
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-stone-900 via-amber-950 to-stone-900 text-white">
      <header className="border-b border-white/10 backdrop-blur-sm sticky top-0 bg-stone-900/70 z-20">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 hover:opacity-80">
            <span className="text-2xl">☕</span>
            <span className="text-xl font-bold">CoffeeCell</span>
          </Link>
          <h1 className="text-lg font-semibold text-amber-300">🗺️ Yakın Dükkânlar</h1>
        </div>
      </header>

      {/* Semt preset'leri */}
      <div className="max-w-7xl mx-auto px-6 py-4 flex gap-2 overflow-x-auto">
        {PRESETS.map((p) => (
          <button
            key={p.name}
            onClick={() => setCenter({ lat: p.lat, lng: p.lng })}
            className={`px-3 py-1.5 rounded-full text-sm whitespace-nowrap transition ${
              center.lat === p.lat && center.lng === p.lng
                ? 'bg-amber-500 text-stone-900 font-semibold'
                : 'bg-white/5 border border-white/10 hover:bg-white/10'
            }`}
          >
            📍 {p.name}
          </button>
        ))}
      </div>

      <main className="max-w-7xl mx-auto px-6 pb-10 grid lg:grid-cols-[1fr_400px] gap-6">
        {/* HARİTA */}
        <div className="h-[600px] rounded-2xl overflow-hidden border border-white/10 bg-stone-900">
          <MapContainer
            center={[center.lat, center.lng]}
            zoom={13}
            style={{ height: '100%', width: '100%' }}
            scrollWheelZoom={true}
          >
            <TileLayer
              attribution='&copy; OpenStreetMap contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <MapRecenter lat={center.lat} lng={center.lng} />
            {shops?.map((shop) => (
              <Marker
                key={shop.id}
                position={[shop.location.latitude, shop.location.longitude]}
              >
                <Popup>
                  <div className="font-sans">
                    <strong className="text-base">{shop.name}</strong>
                    <br />
                    <span className="text-sm text-stone-600">{shop.address}</span>
                    <br />
                    <span className="text-xs text-stone-500">
                      📏 {shop.distance_meters} m
                    </span>
                    <br />
                    <button
                      onClick={() => navigate(`/shops/${shop.id}`)}
                      className="mt-2 bg-amber-500 hover:bg-amber-600 text-stone-900 text-sm font-semibold rounded px-2 py-1"
                    >
                      Menüyü Gör →
                    </button>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>

        {/* LİSTE */}
        <div className="space-y-3">
          {isLoading && <p className="text-stone-400">Yükleniyor...</p>}
          {error && (
            <p className="text-red-400 text-sm">
              Dükkânlar alınamadı. Backend açık mı?
            </p>
          )}
          {shops?.map((shop) => (
            <ShopCard key={shop.id} shop={shop} />
          ))}
        </div>
      </main>
    </div>
  );
}

function ShopCard({ shop }: { shop: ShopWithDistance }) {
  const distanceKm = (shop.distance_meters / 1000).toFixed(1);
  return (
    <Link
      to={`/shops/${shop.id}`}
      className="block bg-white/5 border border-white/10 rounded-xl p-4 hover:bg-white/10 hover:border-amber-500/40 transition"
    >
      <div className="flex items-start justify-between mb-1">
        <h3 className="font-semibold">{shop.name}</h3>
        <span className="text-xs bg-amber-500/20 text-amber-200 rounded-full px-2 py-0.5">
          {distanceKm} km
        </span>
      </div>
      <p className="text-sm text-stone-400 mb-2">{shop.address}</p>
      <div className="flex items-center gap-3 text-xs text-stone-500">
        <span>🕐 {shop.opening_time.slice(0, 5)} - {shop.closing_time.slice(0, 5)}</span>
        {shop.rating > 0 && (
          <span>⭐ {shop.rating.toFixed(1)} ({shop.rating_count})</span>
        )}
      </div>
    </Link>
  );
}