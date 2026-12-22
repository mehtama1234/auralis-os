import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import '@mehtama1234/signal-desk-ui/tokens.css';
import '@mehtama1234/signal-desk-ui/css/core.css';
import '@mehtama1234/signal-desk-ui/css/charts.css';
import '@mehtama1234/signal-desk-ui/css/quality.css';
import '@mehtama1234/signal-desk-ui/css/admin.css';
import '@mehtama1234/signal-desk-ui/css/vision.css';
import '@mehtama1234/signal-desk-ui/fonts.css';
import './styles/auralis.css';
import { App } from './App';

const rootEl = document.getElementById('root');
if (!rootEl) {
  throw new Error('Root element #root not found');
}

createRoot(rootEl).render(
  <StrictMode>
    <App />
  </StrictMode>
);
