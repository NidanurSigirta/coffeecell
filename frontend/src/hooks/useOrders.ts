import { useMutation, useQuery } from '@tanstack/react-query';
import { createOrder, fetchOrderHistory } from '../api/orders';

export function useCreateOrder() {
  return useMutation({
    mutationFn: createOrder,
  });
}

export function useOrderHistory() {
  return useQuery({
    queryKey: ['orders', 'history'],
    queryFn: () => fetchOrderHistory(),
  });
}