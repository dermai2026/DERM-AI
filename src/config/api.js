// src/config/api.js
export const API_BASE_URL =
  import.meta.env.MODE === "production"
    ? "https://derm-ai-hosting.onrender.com" // Production Render URL
    : "http://localhost:8000";               // Dev localhost
