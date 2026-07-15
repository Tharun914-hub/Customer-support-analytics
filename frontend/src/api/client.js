import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:5000";

export const api = axios.create({ baseURL });

export const getHealth = () => api.get("/api/health").then((r) => r.data);
export const getTickets = (params = {}) => api.get("/api/tickets", { params }).then((r) => r.data);
export const getAnalyticsSummary = () => api.get("/api/analytics/summary").then((r) => r.data);
export const classifyTicket = (text) => api.post("/api/tickets/classify", { text }).then((r) => r.data);
export const draftReply = (text) => api.post("/api/tickets/draft-reply", { text }).then((r) => r.data);
