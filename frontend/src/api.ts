import axios from "axios";
import { getToken, logout } from "./auth";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/api/v1",
  headers: {
    "Content-Type": "application/json"
  },
  withCredentials: true  // Enable credentials for CORS
});

api.interceptors.request.use(
  (config) => {
    const token = getToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    console.log("API Request:", {
      method: config.method?.toUpperCase(),
      url: config.url,
      baseURL: config.baseURL,
      headers: config.headers,
      data: config.data
    });
    return config;
  },
  (error) => {
    console.error("Request interceptor error:", error);
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (res) => {
    console.log("API Response:", {
      status: res.status,
      statusText: res.statusText,
      url: res.config.url,
      data: res.data
    });
    return res;
  },
  (err) => {
    console.error("API Error:", {
      message: err.message,
      status: err?.response?.status,
      statusText: err?.response?.statusText,
      data: err?.response?.data,
      headers: err?.response?.headers,
      config: {
        method: err?.config?.method,
        url: err?.config?.url,
        baseURL: err?.config?.baseURL
      }
    });
    // Simple global handling: if unauthorized, clear token
    if (err?.response?.status === 401) {
      logout();
      // optionally reload or redirect could be done in UI
    }
    return Promise.reject(err);
  }
);

export default api;