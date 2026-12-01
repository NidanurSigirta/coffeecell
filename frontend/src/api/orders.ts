import { apiClient } from './client';

export type OrderStatus =
  | 'PENDING'
  | 'ACCEPTED'
  | 'PREPARING'
  | 'READY'
  | 'COMPLETED'
  | 'CANCELLED';

export interface OrderItemCreate {
  product_id: string;
  quantity: number;
  selected_options?: Record<string, any> | null;
}

export interface CreateOrderPayload {
  shop_id: string;
  items: OrderItemCreate[];
  notes?: string;
}

export interface OrderResponse {
  id: string;
  user_id: string;
  shop_id: string;
  subscription_id: string | null;
  status: OrderStatus;
  payment_method: string;
  total_price: string;
  notes: string | null;
  created_at: string;
  items: Array<{
    id: string;
    product_id: string;
    product_name_snapshot: string;
    unit_price: string;
    quantity: number;
    selected_options: Record<string, any> | null;
  }>;
}

export interface QRPayload {
  order_id: string;
  user_id: string;
  shop_id: string;
  created_at: string;
  signature: string;
}

export interface OrderWithQRResponse {
  order: OrderResponse;
  qr_payload: QRPayload;
  qr_image_url: string;
}

export async function createOrder(payload: CreateOrderPayload): Promise<OrderWithQRResponse> {
  const { data } = await apiClient.post<OrderWithQRResponse>('/orders', payload);
  return data;
}

export async function fetchOrderHistory(limit = 20): Promise<OrderResponse[]> {
  const { data } = await apiClient.get<OrderResponse[]>('/orders/history', {
    params: { limit },
  });
  return data;
}