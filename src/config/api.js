// api.js or axios config
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

export default {
  baseURL: API_BASE_URL,
  // ... other config
};