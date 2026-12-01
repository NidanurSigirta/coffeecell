import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { useAuthStore } from '../stores/authStore';

interface User {
  id: string;
  phone_number: string;
  full_name: string;
  email: string | null;
  role: string;
  is_active: boolean;
}

export function HomePage() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const logout = useAuthStore((s) => s.logout);
  const navigate = useNavigate();

  useEffect(() => {
    apiClient
      .get<User>('/auth/me')
      .then((resp) => setUser(resp.data))
      .finally(() => setLoading(false));
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-stone-900 via-amber-950 to-stone-900 text-white">
      <header className="border-b border-white/10 backdrop-blur-sm sticky top-0 bg-stone-900/50 z-10">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-2xl">☕</span>
            <span className="text-xl font-bold">CoffeeCell</span>
          </div>
          <button
            onClick={handleLogout}
            className="text-sm text-stone-300 hover:text-amber-300 transition"
          >
            Çıkış Yap
          </button>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-10">
        {loading ? (
          <p className="text-stone-400">Yükleniyor...</p>
        ) : user ? (
          <>
            <div className="mb-10">
              <h1 className="text-4xl font-bold mb-2">
                Hoş geldin, <span className="text-amber-300">{user.full_name}</span>!
              </h1>
              <p className="text-stone-400">
                {user.phone_number} · {user.role}
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-4">
  {[
    { icon: '🗺️', title: 'Yakın Dükkânlar', desc: 'Konum tabanlı arama', to: '/shops' },
    { icon: '☕', title: 'Siparişlerim', desc: 'Geçmiş + QR kodları', to: '/orders' },
    { icon: '🤖', title: 'Barista Bot', desc: 'AI ile sohbet et', to: '/chat' },
  ].map((card) => (
    <Link
      key={card.title}
      to={card.to}
      className="bg-white/5 border border-white/10 rounded-xl p-6 hover:bg-white/10 hover:border-amber-500/40 transition cursor-pointer"
    >
      <div className="text-3xl mb-3">{card.icon}</div>
      <h3 className="font-semibold mb-1">{card.title}</h3>
      <p className="text-sm text-stone-400">{card.desc}</p>
    </Link>
  ))}
</div>

            <div className="mt-10 bg-amber-500/5 border border-amber-500/20 rounded-xl p-4 text-sm text-amber-200">
              ✅ Backend'e gerçek bağlantı çalışıyor! JWT doğrulandı, /auth/me endpoint'i cevap verdi.
            </div>
          </>
        ) : (
          <p className="text-red-400">Kullanıcı bilgisi alınamadı.</p>
        )}
      </main>
    </div>
  );
}