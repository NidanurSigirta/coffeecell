import { useQuery } from '@tanstack/react-query';
import { fetchNearbyShops, fetchShopMenu } from '../api/shops';

export function useNearbyShops(lat: number, lng: number, radius = 10000) {
  return useQuery({
    queryKey: ['shops', 'nearby', lat, lng, radius],
    queryFn: () => fetchNearbyShops(lat, lng, radius),
  });
}

export function useShopMenu(shopId: string | undefined) {
  return useQuery({
    queryKey: ['shops', shopId, 'menu'],
    queryFn: () => fetchShopMenu(shopId!),
    enabled: !!shopId,
  });
}