import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth tokens if needed
api.interceptors.request.use(
  (config) => {
    // Add auth token here if needed
    // const token = localStorage.getItem('token');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// API methods
export const climateAPI = {
  // Chat/Q&A
  askQuestion: async (question, language = 'en', n_contexts = 5) => {
    const response = await api.post('/api/chat', {
      question,
      language,
      n_contexts,
    });
    return response.data;
  },

  // Adaptation Planning
  generatePlan: async (planData) => {
    const response = await api.post('/api/plan', {
      location: planData.location,
      vulnerabilities: planData.vulnerabilities,
      sector: planData.sector,
      resources: planData.resources || 'limited',
      time_horizon: planData.timeHorizon || '5 years',
      language: planData.language || 'en',
    });
    return response.data;
  },

  // Funding Search
  searchFunding: async (searchData) => {
    const response = await api.post('/api/funding', {
      project_description: searchData.description,
      location: searchData.location,
      sector: searchData.sector,
      budget_range: searchData.budgetRange || 'unknown',
      language: searchData.language || 'en',
    });
    return response.data;
  },

  // Translation
  translate: async (text, sourceLang, targetLang, technicalLevel = 'general') => {
    const response = await api.post('/api/translate', {
      text,
      source_language: sourceLang,
      target_language: targetLang,
      technical_level: technicalLevel,
    });
    return response.data;
  },

  // Search Knowledge Base
  searchDocuments: async (query, nResults = 5, documentType = null) => {
    const response = await api.post('/api/search', {
      query,
      n_results: nResults,
      document_type: documentType,
    });
    return response.data;
  },

  // Get system stats
  getStats: async () => {
    const response = await api.get('/api/stats');
    return response.data;
  },

  // Get supported languages
  getLanguages: async () => {
    const response = await api.get('/api/languages');
    return response.data;
  },

  // Get climate sectors
  getSectors: async () => {
    const response = await api.get('/api/sectors');
    return response.data;
  },

  // Get vulnerability types
  getVulnerabilities: async () => {
    const response = await api.get('/api/vulnerabilities');
    return response.data;
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

export default climateAPI;
