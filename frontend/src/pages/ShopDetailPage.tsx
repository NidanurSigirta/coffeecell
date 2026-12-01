import { useEffect, useMemo, useState } from 'react';
import { apiClient } from '../api/client';
import { Link, useParams } from 'react-router-dom';
import { useShopMenu, useNearbyShops } from '../hooks/useShops';
import { useCreateOrder } from '../hooks/useOrders';
import type { MenuItem } from '../api/shops';
import type { OrderWithQRResponse } from '../api/orders';

interface CartLine {
  product: MenuItem;
  quantity: number;
  selected_options: Record<string, any>;
  unit_price: number;
}

export function ShopDetailPage() {
  const { shopId } = useParams<{ shopId: string }>();
  const { data: menu, isLoading: menuLoading } = useShopMenu(shopId);
  // Shop bilgisini "en yakın" listesinden pick edeceğiz (basit MVP)
  const { data: allShops } = useNearbyShops(41.0370, 28.9850);
  const shop = allShops?.find((s) => s.id === shopId);

  const [cart, setCart] = useState<CartLine[]>([]);
  const [orderResult, setOrderResult] = useState<OrderWithQRResponse | null>(null);
  const [notes, setNotes] = useState('');
  const createOrderMutation = useCreateOrder();

  const totalPrice = useMemo(
    () => cart.reduce((sum, line) => sum + line.unit_price * line.quantity, 0),
    [cart]
  );

  const totalItems = useMemo(
    () => cart.reduce((sum, line) => sum + line.quantity, 0),
    [cart]
  );

  const addToCart = (product: MenuItem, options: Record<string, any>) => {
    const unitPrice = Number(product.base_price);  // basit MVP: boyut delta'sını ekleme fiyata
    setCart((prev) => [
      ...prev,
      { product, quantity: 1, selected_options: options, unit_price: unitPrice },
    ]);
  };

  const removeFromCart = (index: number) => {
    setCart((prev) => prev.filter((_, i) => i !== index));
  };

  const handleCreateOrder = async () => {
    if (!shopId || cart.length === 0) return;
    const result = await createOrderMutation.mutateAsync({
      shop_id: shopId,
      items: cart.map((line) => ({
        product_id: line.product.id,
        quantity: line.quantity,
        selected_options: line.selected_options,
      })),
      notes: notes || undefined,
    });
    setOrderResult(result);
    setCart([]);
    setNotes('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-stone-900 via-amber-950 to-stone-900 text-white pb-32">
      <header className="border-b border-white/10 backdrop-blur-sm sticky top-0 bg-stone-900/70 z-20">
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link to="/shops" className="text-stone-300 hover:text-amber-300">
            ← Dükkânlar
          </Link>
          <Link to="/" className="flex items-center gap-2 hover:opacity-80">
            <span className="text-xl">☕</span>
            <span className="font-bold">CoffeeCell</span>
          </Link>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-6 py-8">
        {/* SHOP INFO */}
        {shop && (
          <div className="mb-8">
            <h1 className="text-3xl font-bold mb-1">{shop.name}</h1>
            <p className="text-stone-400">{shop.address}</p>
            <div className="mt-2 flex items-center gap-3 text-sm text-stone-500">
              <span>🕐 {shop.opening_time.slice(0, 5)} - {shop.closing_time.slice(0, 5)}</span>
              {shop.rating > 0 && <span>⭐ {shop.rating.toFixed(1)}</span>}
            </div>
          </div>
        )}

        {/* MENU */}
        {menuLoading && <p className="text-stone-400">Menü yükleniyor...</p>}
        {menu && menu.length === 0 && (
          <p className="text-stone-400">Bu dükkânın menüsü henüz boş.</p>
        )}
        <div className="space-y-4">
          {menu?.map((product) => (
            <MenuItemCard key={product.id} product={product} onAdd={addToCart} />
          ))}
        </div>
      </main>

      {/* CART STICKY BAR */}
      {cart.length > 0 && !orderResult && (
        <div className="fixed bottom-0 inset-x-0 border-t border-amber-500/30 bg-stone-900/95 backdrop-blur-sm z-30">
          <div className="max-w-5xl mx-auto px-6 py-4">
            <div className="flex items-start justify-between gap-4 mb-3">
              <div className="flex-1">
                <div className="text-xs text-stone-400 mb-1">Sepet ({totalItems} ürün)</div>
                <div className="flex flex-wrap gap-2">
                  {cart.map((line, i) => (
                    <span
                      key={i}
                      className="text-xs bg-white/10 rounded-full px-2 py-1 flex items-center gap-1"
                    >
                      {line.product.name}
                      {line.selected_options.size && ` (${line.selected_options.size})`}
                      <button
                        onClick={() => removeFromCart(i)}
                        className="text-stone-400 hover:text-red-400 ml-1"
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              </div>
              <div className="text-right">
                <div className="text-xs text-stone-400">Toplam</div>
                <div className="text-2xl font-bold text-amber-300">{totalPrice.toFixed(2)} TL</div>
              </div>
            </div>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Baristaya not (opsiyonel)"
              className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 mb-3 text-sm focus:outline-none focus:border-amber-500"
            />
            <button
              onClick={handleCreateOrder}
              disabled={createOrderMutation.isPending}
              className="w-full bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-stone-900 font-semibold rounded-lg py-3"
            >
              {createOrderMutation.isPending ? 'Sipariş veriliyor...' : `Sipariş Ver — ${totalPrice.toFixed(2)} TL`}
            </button>
            {createOrderMutation.error && (
              <div className="mt-2 text-sm text-red-300">
                {(createOrderMutation.error as any).response?.data?.detail || 'Hata oluştu'}
              </div>
            )}
          </div>
        </div>
      )}

      {/* ORDER SUCCESS MODAL */}
      {orderResult && (
        <OrderSuccessModal result={orderResult} onClose={() => setOrderResult(null)} />
      )}
    </div>
  );
}

// -----------------------------
// MENU ITEM CARD
// -----------------------------
function MenuItemCard({
  product,
  onAdd,
}: {
  product: MenuItem;
  onAdd: (p: MenuItem, options: Record<string, any>) => void;
}) {
  const sizes = product.customization_options?.sizes as
    | Array<{ name: string; price_delta: number }>
    | undefined;
  const milkTypes = product.customization_options?.milk_types as string[] | undefined;

  const [size, setSize] = useState<string | undefined>(sizes?.[0]?.name);
  const [milkType, setMilkType] = useState<string | undefined>(milkTypes?.[0]);

  const handleAdd = () => {
    const options: Record<string, any> = {};
    if (size) options.size = size;
    if (milkType) options.milk_type = milkType;
    onAdd(product, options);
  };

  return (
    <div className="bg-white/5 border border-white/10 rounded-xl p-4">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <h3 className="font-semibold mb-1">{product.name}</h3>
          {product.description && (
            <p className="text-sm text-stone-400 mb-2">{product.description}</p>
          )}
          <span className="text-xs text-stone-500 uppercase tracking-wide">
            {product.category}
          </span>
        </div>
        <div className="text-right">
          <div className="text-lg font-bold text-amber-300">{Number(product.base_price).toFixed(2)} TL</div>
        </div>
      </div>

      {(sizes || milkTypes) && (
        <div className="mt-3 flex flex-wrap gap-3 text-sm">
          {sizes && (
            <div>
              <div className="text-xs text-stone-500 mb-1">Boyut</div>
              <div className="flex gap-1">
                {sizes.map((s) => (
                  <button
                    key={s.name}
                    onClick={() => setSize(s.name)}
                    className={`px-2 py-1 rounded-md text-xs ${
                      size === s.name
                        ? 'bg-amber-500 text-stone-900 font-semibold'
                        : 'bg-white/5 hover:bg-white/10'
                    }`}
                  >
                    {s.name}
                  </button>
                ))}
              </div>
            </div>
          )}
          {milkTypes && (
            <div>
              <div className="text-xs text-stone-500 mb-1">Süt</div>
              <div className="flex gap-1">
                {milkTypes.map((m) => (
                  <button
                    key={m}
                    onClick={() => setMilkType(m)}
                    className={`px-2 py-1 rounded-md text-xs ${
                      milkType === m
                        ? 'bg-amber-500 text-stone-900 font-semibold'
                        : 'bg-white/5 hover:bg-white/10'
                    }`}
                  >
                    {m}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <button
        onClick={handleAdd}
        className="mt-3 bg-amber-500/20 hover:bg-amber-500/30 text-amber-200 font-semibold rounded-lg px-4 py-2 text-sm"
      >
        + Sepete Ekle
      </button>
    </div>
  );
}

// -----------------------------
// ORDER SUCCESS MODAL
// -----------------------------
function OrderSuccessModal({
  result,
  onClose,
}: {
  result: OrderWithQRResponse;
  onClose: () => void;
}) {
  const qrUrl = `http://localhost:8000${result.qr_image_url}`;
  // QR görseli Authorization gerektiriyor; blob olarak çekmek gerek
  const [qrBlob, setQrBlob] = useState<string | null>(null);

  // QR'ı auth header ile çek, blob URL yarat
  useEffect(() => {
  // qr_image_url "/api/v1/orders/..." şeklinde geliyor; baseURL de "/api/v1" içerdiği için
  // duplikasyon olmasın diye prefix'i çıkarıyoruz.
  const path = result.qr_image_url.replace(/^\/api\/v1/, '');
  apiClient
    .get(path, { responseType: 'blob' })
    .then((resp) => {
      const url = URL.createObjectURL(resp.data);
      setQrBlob(url);
    })
    .catch((err) => console.error('QR load error:', err));
}, [result.qr_image_url]);

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-6">
      <div className="bg-stone-900 border border-amber-500/40 rounded-2xl max-w-md w-full p-6">
        <div className="text-center mb-5">
          <div className="text-5xl mb-2">🎉</div>
          <h2 className="text-2xl font-bold text-amber-300 mb-1">Sipariş Alındı!</h2>
          <p className="text-sm text-stone-400">
            Durum: <span className="text-amber-200 font-semibold">{result.order.status}</span>
          </p>
          <p className="text-lg font-bold mt-2">{result.order.total_price} TL</p>
        </div>

        <div className="bg-white rounded-xl p-4 mb-4 flex items-center justify-center">
          {qrBlob ? (
            <img src={qrBlob} alt="QR Kod" className="w-full h-auto max-w-[280px]" />
          ) : (
            <div className="w-[280px] h-[280px] flex items-center justify-center text-stone-500">
              QR yükleniyor...
            </div>
          )}
        </div>

        <p className="text-xs text-stone-400 text-center mb-4">
          Dükkânda bu QR kodunu okut, kahveni teslim al. ☕
        </p>

        <button
          onClick={onClose}
          className="w-full bg-amber-500 hover:bg-amber-600 text-stone-900 font-semibold rounded-lg py-2.5"
        >
          Kapat
        </button>
      </div>
    </div>
  );
}