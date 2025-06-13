import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 180000, // 3 minutes timeout to match backend
});

// Request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    
    // Handle specific error cases
    if (error.response?.status === 401) {
      // Handle unauthorized access
      console.error('Unauthorized access');
    } else if (error.response?.status >= 500) {
      // Handle server errors
      console.error('Server error occurred');
    }
    
    return Promise.reject(error);
  }
);

// Database API
export const databaseAPI = {
  // Test database connection
  testConnection: async (config) => {
    try {
      const response = await api.post('/database/test-connection', config);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Connection test failed');
    }
  },

  // Connect to database
  connect: async (config) => {
    try {
      const response = await api.post('/database/connect', config);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Database connection failed');
    }
  },

  // Get database schema
  getSchema: async () => {
    try {
      const response = await api.get('/database/schema');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to retrieve schema');
    }
  },

  // Disconnect from database
  disconnect: async () => {
    try {
      const response = await api.post('/database/disconnect');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to disconnect');
    }
  },

  // Get connection status
  getStatus: async () => {
    try {
      const response = await api.get('/database/status');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to get status');
    }
  },
};

// Query API
export const queryAPI = {
  // Generate SQL queries from natural language
  generateQueries: async (question) => {
    try {
      const response = await api.post('/query/generate', { question });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query generation failed');
    }
  },

  // Execute SQL query
  executeQuery: async (query) => {
    try {
      const response = await api.post('/query/execute', { query });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query execution failed');
    }
  },

  // Get query execution plan
  explainQuery: async (query) => {
    try {
      const response = await api.post('/query/explain', { query });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to get execution plan');
    }
  },

  // Compare multiple queries
  compareQueries: async (queries) => {
    try {
      const response = await api.post('/query/compare', { queries });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query comparison failed');
    }
  },

  // Validate query syntax
  validateQuery: async (query) => {
    try {
      const response = await api.post('/query/validate', { query });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query validation failed');
    }
  },
};

// Optimization API
export const optimizationAPI = {
  // Optimize SQL query
  optimizeQuery: async (query, performanceContext = '') => {
    try {
      const response = await api.post('/optimization/optimize', { 
        query, 
        performance_context: performanceContext 
      });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query optimization failed');
    }
  },

  // Get optimization suggestions
  getSuggestions: async (query) => {
    try {
      const response = await api.post('/optimization/suggestions', { query });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to get optimization suggestions');
    }
  },

  // Check LLM model status
  checkModelStatus: async () => {
    try {
      const response = await api.get('/optimization/models/status');
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Failed to check model status');
    }
  },

  // Benchmark queries
  benchmarkQueries: async (queries, iterations = 3) => {
    try {
      const response = await api.post('/optimization/benchmark', { 
        queries, 
        iterations 
      });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Query benchmarking failed');
    }
  },
};

// Health check API
export const healthAPI = {
  // Check API health
  checkHealth: async () => {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      throw new Error('API health check failed');
    }
  },

  // Check backend status
  checkStatus: async () => {
    try {
      const response = await api.get('/');
      return response.data;
    } catch (error) {
      throw new Error('Backend status check failed');
    }
  },
};

export default api;
