const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 4000;

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    service: 'Proxy Server',
    timestamp: new Date().toISOString(),
    backend: 'http://localhost:8001',
    frontend: 'http://localhost:3000'
  });
});

// API routes - proxy to backend
app.use('/api', createProxyMiddleware({
  target: 'http://localhost:8001',
  changeOrigin: true,
  pathRewrite: {
    '^/api': '', // Remove /api prefix when forwarding to backend
  },
  onError: (err, req, res) => {
    console.error('Backend proxy error:', err.message);
    res.status(500).json({ error: 'Backend service unavailable' });
  }
}));

// WebSocket proxy for real-time features
app.use('/ws', createProxyMiddleware({
  target: 'http://localhost:8001',
  changeOrigin: true,
  ws: true,
  onError: (err, req, res) => {
    console.error('WebSocket proxy error:', err.message);
  }
}));

// All other routes - proxy to frontend
app.use('/', createProxyMiddleware({
  target: 'http://localhost:3000',
  changeOrigin: true,
  onError: (err, req, res) => {
    console.error('Frontend proxy error:', err.message);
    res.status(500).send('Frontend service unavailable');
  }
}));

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Proxy server running on port ${PORT}`);
  console.log(`Frontend: http://localhost:3000 -> http://localhost:${PORT}`);
  console.log(`Backend: http://localhost:8001 -> http://localhost:${PORT}/api`);
});
