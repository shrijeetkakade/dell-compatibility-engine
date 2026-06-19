import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_BASE}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

// ─── Auth ────────────────────────────────────────────────
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
};

// ─── Devices ─────────────────────────────────────────────
export const devicesApi = {
  list: (params?: Record<string, unknown>) =>
    api.get('/devices', { params }),
  get: (id: string) => api.get(`/devices/${id}`),
  create: (data: Record<string, unknown>) => api.post('/devices', data),
  update: (id: string, data: Record<string, unknown>) =>
    api.put(`/devices/${id}`, data),
  delete: (id: string) => api.delete(`/devices/${id}`),
  getState: (id: string) => api.get(`/devices/${id}/state`),
  getStates: (id: string) => api.get(`/devices/${id}/states`),
  createState: (id: string, data: Record<string, unknown>) =>
    api.post(`/devices/${id}/state`, data),
};

// ─── Documents ───────────────────────────────────────────
export const documentsApi = {
  list: (params?: Record<string, unknown>) =>
    api.get('/documents', { params }),
  get: (id: string) => api.get(`/documents/${id}`),
  upload: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
    });
  },
  delete: (id: string) => api.delete(`/documents/${id}`),
};

// ─── Compliance ──────────────────────────────────────────
export const complianceApi = {
  validate: (data: { device_ids?: string[]; validate_all?: boolean }) =>
    api.post('/validate', data),
  violations: (params?: Record<string, unknown>) =>
    api.get('/violations', { params }),
  getViolation: (id: string) => api.get(`/violations/${id}`),
  rules: (params?: Record<string, unknown>) =>
    api.get('/rules', { params }),
};

// ─── Graph ───────────────────────────────────────────────
export const graphApi = {
  get: (params?: Record<string, unknown>) =>
    api.get('/graph', { params }),
  getNode: (uid: string) => api.get(`/graph/node/${uid}`),
  stats: () => api.get('/graph/stats'),
  build: (data?: Record<string, unknown>) =>
    api.post('/graph/build', data || {}),
};

// ─── Dashboard ───────────────────────────────────────────
export const dashboardApi = {
  get: () => api.get('/dashboard'),
};

// ─── Simulation ──────────────────────────────────────────
export const simulationApi = {
  create: (data: Record<string, unknown>) => api.post('/simulate', data),
  list: (params?: Record<string, unknown>) =>
    api.get('/simulations', { params }),
  get: (id: string) => api.get(`/simulations/${id}`),
};

// ─── Remediation ─────────────────────────────────────────
export const remediationApi = {
  create: (data: Record<string, unknown>) => api.post('/remediate', data),
  list: (params?: Record<string, unknown>) =>
    api.get('/remediations', { params }),
  get: (id: string) => api.get(`/remediations/${id}`),
};

// ─── Chat ────────────────────────────────────────────────
export const chatApi = {
  send: (data: { message: string; context?: Record<string, unknown>; conversation_id?: string }) =>
    api.post('/chat', data),
};
