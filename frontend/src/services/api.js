/**
 * API client with authentication
 */
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const apiClient = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor to add auth token
export const setupInterceptors = (getAccessToken) => {
    apiClient.interceptors.request.use(
        async (config) => {
            const token = await getAccessToken();
            if (token) {
                config.headers.Authorization = `Bearer ${token}`;
            }
            return config;
        },
        (error) => Promise.reject(error)
    );

    apiClient.interceptors.response.use(
        (response) => response,
        (error) => {
            if (error.response?.status === 401) {
                // Token expired, redirect to login
                window.location.href = '/';
            }
            return Promise.reject(error);
        }
    );
};

// API endpoints
export const api = {
    // Detections
    getDetections: (params) => apiClient.get('/detections', { params }),
    getDetection: (id) => apiClient.get(`/detections/${id}`),
    approveDetection: (id, data) => apiClient.post(`/detections/${id}/approve`, data),
    rejectDetection: (id, reason) => apiClient.post(`/detections/${id}/reject`, { reason }),
    deleteDetection: (id) => apiClient.delete(`/detections/${id}`),
    getMapDetections: (bounds) => apiClient.get('/detections/map', { params: bounds }),

    // Devices
    getDevices: () => apiClient.get('/devices'),
    getDevice: (id) => apiClient.get(`/devices/${id}`),
    updateDevice: (id, data) => apiClient.put(`/devices/${id}`, data),

    // Analytics
    getSummaryStats: (days = 30) => apiClient.get('/analytics/summary', { params: { days } }),
    getCategoryStats: (days = 30) => apiClient.get('/analytics/by-category', { params: { days } }),
    getHeatmapData: (days = 30) => apiClient.get('/analytics/heatmap', { params: { days } }),

    // Users
    getCurrentUser: () => apiClient.get('/users/me'),
    getUsers: () => apiClient.get('/users'),
    createUser: (data) => apiClient.post('/users', data),
    deleteUser: (id) => apiClient.delete(`/users/${id}`),
};
