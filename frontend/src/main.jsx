import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './context/AuthContext';
import App from './App';
import './styles/base.css';

const queries = new QueryClient({ defaultOptions: {
  queries: { staleTime: 30000, refetchOnWindowFocus: false,
    retry: (count, error) => count < 1 && ![401, 403, 404].includes(error.response?.status) },
  mutations: { retry: false },
} });

createRoot(document.getElementById('root')).render(<StrictMode><QueryClientProvider client={queries}>
  <BrowserRouter><AuthProvider><App /></AuthProvider></BrowserRouter>
</QueryClientProvider></StrictMode>);
