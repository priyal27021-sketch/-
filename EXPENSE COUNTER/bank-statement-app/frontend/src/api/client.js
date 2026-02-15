import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadStatement = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const getMonths = async () => {
  const response = await api.get('/months');
  return response.data;
};

export const getDashboardData = async (month, year) => {
  const params = {};
  if (month) params.month = month;
  if (year) params.year = year;
  const response = await api.get('/dashboard', { params });
  return response.data;
};

export const getDashboardSummary = async () => {
  const response = await api.get('/dashboard/summary');
  return response.data;
};

export const getTransactions = async (month, year, category, limit = 100) => {
  const params = { limit };
  if (month) params.month = month;
  if (year) params.year = year;
  if (category) params.category = category;
  const response = await api.get('/transactions', { params });
  return response.data;
};

export const getFinancialModel = async (month, year) => {
  const params = {};
  if (month) params.month = month;
  if (year) params.year = year;
  const response = await api.get('/financial-model', { params });
  return response.data;
};

export const clearDatabase = async () => {
  const response = await api.delete('/system/clear');
  return response.data;
};

export default api;
