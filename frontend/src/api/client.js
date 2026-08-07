import axios from 'axios';

const api = axios.create({
  baseURL: window.VEXORPH_API_BASE || '/api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 300000, // 5 minutes for LLM operations & fallbacks
});

export default api;
