const API_BASE = '/api';

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

// Providers
export async function getProviders() {
  return fetchAPI<Array<{
    id: number;
    name: string;
    type: string;
    base_url: string;
    model: string;
    created_at: string;
  }>>('/providers');
}

export async function createProvider(provider: {
  name: string;
  type: string;
  base_url: string;
  model: string;
  api_key?: string;
}) {
  return fetchAPI<{ id: number; name: string }>('/providers', {
    method: 'POST',
    body: JSON.stringify(provider),
  });
}

// Tests
export async function runBoundaryTest(request: {
  provider: { name: string; type: string; base_url: string; model: string; api_key?: string };
  min_chars?: number;
  max_chars?: number;
  tolerance?: number;
}) {
  return fetchAPI<import('./types').BoundaryResult>('/tests/boundary', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function runNeedleTest(request: {
  provider: { name: string; type: string; base_url: string; model: string; api_key?: string };
  char_count?: number;
  positions?: number[];
  needle?: string;
}) {
  return fetchAPI<import('./types').NeedleResult>('/tests/needle', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function runTpsTest(request: {
  provider: { name: string; type: string; base_url: string; model: string; api_key?: string };
  test_sizes?: number[];
}) {
  return fetchAPI<import('./types').TpsResult>('/tests/tps', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function runStabilityTest(request: {
  provider: { name: string; type: string; base_url: string; model: string; api_key?: string };
  char_count?: number;
  repeat?: number;
}) {
  return fetchAPI<import('./types').StabilityResult>('/tests/stability', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

// Reports
export async function getReports(params?: {
  provider_name?: string;
  test_type?: string;
  limit?: number;
}) {
  const searchParams = new URLSearchParams();
  if (params?.provider_name) searchParams.set('provider_name', params.provider_name);
  if (params?.test_type) searchParams.set('test_type', params.test_type);
  if (params?.limit) searchParams.set('limit', params.limit.toString());

  const query = searchParams.toString();
  return fetchAPI<import('./types').TestReport[]>(`/reports${query ? `?${query}` : ''}`);
}

export async function getReport(id: number) {
  return fetchAPI<import('./types').TestReportDetail>(`/reports/${id}`);
}

export async function deleteReport(id: number) {
  return fetchAPI<{ deleted: boolean }>(`/reports/${id}`, { method: 'DELETE' });
}

// WebSocket
export function createTestWebSocket(onMessage: (data: unknown) => void): WebSocket {
  const ws = new WebSocket(`ws://${window.location.host}/api/ws/test`);
  ws.onmessage = (event) => {
    onMessage(JSON.parse(event.data));
  };
  return ws;
}
