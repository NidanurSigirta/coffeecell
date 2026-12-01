import { apiClient } from './client';

export interface ShopWithDistance {
  id: string;
  name: string;
  address: string;
  location: { latitude: number; longitude: number };
  opening_time: string;
  closing_time: string;
  rating: number;
  rating_count: number;
  is_active: boolean;
  distance_meters: number;
}

export interface MenuItem {
  id: string;
  name: string;
  description: string | null;
  category: string;
  base_price: string;
  image_url: string | null;
  is_available: boolean;
  customization_options: Record<string, any> | null;
}

export async function fetchNearbyShops(
  lat: number,
  lng: number,
  radius_m = 10000,
  limit = 20
): Promise<ShopWithDistance[]> {
  const { data } = await apiClient.get<ShopWithDistance[]>('/shops', {
    params: { lat, lng, radius_m, limit },
  });
  return data;
}

export async function fetchShopMenu(shopId: string): Promise<MenuItem[]> {
  const { data } = await apiClient.get<MenuItem[]>(`/shops/${shopId}/menu`);
  return data;
}