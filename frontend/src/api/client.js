import axios from 'axios';

const api = axios.create({
  baseURL: '/',
  headers: { 'Content-Type': 'application/json' },
  timeout: 120000,
});

// Attach user key to every request that needs it
api.interceptors.request.use((config) => {
  const key = localStorage.getItem('vexorph_key');
  if (key && (config.method === 'post' || config.method === 'put')) {
    config.data = config.data || {};
    if (typeof config.data === 'object' && !config.data.key) {
      config.data = { ...config.data, key };
    }
  }
  return config;
});

export default api;
