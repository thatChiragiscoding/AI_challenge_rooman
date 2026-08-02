/**
 * api.js — Centralized Axios API client.
 * 
 * All backend calls go through this module.
 * Base URL is configured via Vite env variable.
 * Consistent error handling via interceptors.
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000, // 30s timeout for AI responses
});

// ── Response interceptor — normalize errors ────────────────────────────────
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'An unexpected error occurred';
    return Promise.reject(new Error(message));
  }
);

// ── Leads ──────────────────────────────────────────────────────────────────
export const leadsApi = {
  getAll: () => api.get('/api/leads'),
  getById: (id) => api.get(`/api/leads/${id}`),
};

// ── Qualification ──────────────────────────────────────────────────────────
export const qualificationApi = {
  submit: (leadId, data) => api.post(`/api/leads/${leadId}/qualify`, data),
  getScore: (leadId) => api.get(`/api/leads/${leadId}/score`),
};

// ── Chat ───────────────────────────────────────────────────────────────────
export const chatApi = {
  startConversation: (leadId) => api.post(`/api/leads/${leadId}/chat/start`),
  sendMessage: (leadId, message) => api.post(`/api/leads/${leadId}/chat`, { message }),
  getHistory: (leadId) => api.get(`/api/leads/${leadId}/conversation`),
};

// ── Escalation ─────────────────────────────────────────────────────────────
export const escalationApi = {
  getForLead: (leadId) => api.get(`/api/leads/${leadId}/escalation`),
  escalate: (leadId, data) => api.post(`/api/leads/${leadId}/escalate`, data),
  resolve: (leadId) => api.patch(`/api/leads/${leadId}/escalation/resolve`),
  listAll: () => api.get('/api/escalations'),
};

// ── Follow-up ──────────────────────────────────────────────────────────────
export const followupApi = {
  generate: (leadId, channel = 'email') =>
    api.post(`/api/leads/${leadId}/followup?channel=${channel}`),
  get: (leadId) => api.get(`/api/leads/${leadId}/followup`),
};

// ── Dashboard ──────────────────────────────────────────────────────────────
export const dashboardApi = {
  getStats: () => api.get('/api/dashboard/stats'),
};

export default api;
