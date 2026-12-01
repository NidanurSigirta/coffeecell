import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { useAuthStore } from '../stores/authStore';

export function LoginPage() {
  const [step, setStep] = useState<'phone' | 'otp'>('phone');
  const [phone, setPhone] = useState('+905551234567');
  const [fullName, setFullName] = useState('Nidanur Sıgırta');
  const [otp, setOtp] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const setTokens = useAuthStore((s) => s.setTokens);
  const navigate = useNavigate();

  const handleSendOTP = async () => {
    setLoading(true);
    setError(null);
    try {
      await apiClient.post('/auth/register', {
        phone_number: phone,
        full_name: fullName,
      });
      setStep('otp');
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Bir hata oluştu');
    }
    setLoading(false);
  };

  const handleVerifyOTP = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await apiClient.post('/auth/verify-otp', {
        phone_number: phone,
        code: otp,
      });
      setTokens(resp.data.access_token, resp.data.refresh_token);
      navigate('/');
    } catch (e: any) {
      setError(e.response?.data?.detail || 'OTP geçersiz');
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-stone-900 via-amber-950 to-stone-900 flex items-center justify-center text-white px-6">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-amber-500/10 border border-amber-500/30 mb-4">
            <span className="text-4xl">☕</span>
          </div>
          <h1 className="text-4xl font-extrabold bg-gradient-to-r from-amber-200 to-amber-400 bg-clip-text text-transparent">
            CoffeeCell
          </h1>
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-6 backdrop-blur-sm">
          {step === 'phone' ? (
            <>
              <h2 className="text-xl font-semibold mb-4">Giriş / Kayıt</h2>
              <label className="block text-sm text-stone-300 mb-1">Ad Soyad</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 mb-4 focus:outline-none focus:border-amber-500 text-white"
              />
              <label className="block text-sm text-stone-300 mb-1">Telefon</label>
              <input
                type="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 mb-4 focus:outline-none focus:border-amber-500 text-white"
                placeholder="+905551234567"
              />
              <button
                onClick={handleSendOTP}
                disabled={loading}
                className="w-full bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-stone-900 font-semibold rounded-lg py-2.5 transition"
              >
                {loading ? 'Gönderiliyor...' : 'OTP Gönder'}
              </button>
            </>
          ) : (
            <>
              <h2 className="text-xl font-semibold mb-4">OTP Doğrulama</h2>
              <p className="text-sm text-stone-400 mb-4">
                <strong>{phone}</strong> numarasına kod gönderildi (mock: <code className="bg-amber-500/20 text-amber-200 px-1.5 py-0.5 rounded">1234</code>)
              </p>
              <input
                type="text"
                value={otp}
                onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-3 mb-4 focus:outline-none focus:border-amber-500 text-white text-center text-2xl tracking-widest"
                placeholder="1234"
                maxLength={4}
                inputMode="numeric"
              />
              <button
                onClick={handleVerifyOTP}
                disabled={loading || otp.length !== 4}
                className="w-full bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-stone-900 font-semibold rounded-lg py-2.5 mb-3 transition"
              >
                {loading ? 'Doğrulanıyor...' : 'Doğrula & Giriş Yap'}
              </button>
              <button
                onClick={() => {
                  setStep('phone');
                  setOtp('');
                  setError(null);
                }}
                className="w-full text-sm text-stone-400 hover:text-stone-200"
              >
                ← Telefonu değiştir
              </button>
            </>
          )}

          {error && (
            <div className="mt-4 bg-red-500/10 border border-red-500/30 text-red-300 text-sm rounded-lg px-3 py-2">
              {error}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}