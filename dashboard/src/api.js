import axios from "axios";
const base = import.meta.env.VITE_API_URL || "http://localhost:8000";
const api = axios.create({ baseURL: base });

export const getStats = () => api.get("/api/leads/stats").then(r => r.data);
export const getLeads = (params) => api.get("/api/leads", { params }).then(r => r.data);
export const getLead = (id) => api.get(`/api/leads/${id}`).then(r => r.data);
export const postFeedback = (id, outcome) =>
  api.post(`/api/leads/${id}/feedback`, null, { params: { outcome } }).then(r => r.data);
