import axios from 'axios';

const API_BASE = window.VEXORPH_API_BASE || '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 300000, // 5 minutes for LLM operations & fallbacks
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('vexorph.adminToken');
  if (token) config.headers['X-Admin-Token'] = token;
  return config;
});

export async function streamQuery(payload, onDelta, signal) {
  const headers = { 'Content-Type': 'application/json' };
  const token = localStorage.getItem('vexorph.adminToken');
  if (token) headers['X-Admin-Token'] = token;

  const response = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers,
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) {
    let message = `Sorgu başarısız (${response.status})`;
    try {
      const body = await response.json();
      if (body?.detail) message = body.detail;
    } catch {
      const text = await response.text();
      if (text) message = text;
    }
    throw new Error(message);
  }

  const reader = response.body?.getReader();
  if (!reader) throw new Error('Tarayıcı streaming yanıtını desteklemiyor');

  const decoder = new TextDecoder();
  let buffer = '';
  let finalResult = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    let boundary = buffer.indexOf('\n\n');
    while (boundary !== -1) {
      const block = buffer.slice(0, boundary);
      buffer = buffer.slice(boundary + 2);
      const line = block.split('\n').find((item) => item.startsWith('data:'));
      if (line) {
        const event = JSON.parse(line.slice(5).trim());
        if (event.error) throw new Error(event.error);
        if (event.delta) onDelta?.(event.delta);
        if (event.done) finalResult = event;
      }
      boundary = buffer.indexOf('\n\n');
    }
  }

  return finalResult || {};
}

export default api;
