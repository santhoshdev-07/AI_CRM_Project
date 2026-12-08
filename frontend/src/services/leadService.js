import axios from "axios";

export const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api" });
api.interceptors.request.use((config) => {
    const token = localStorage.getItem("crm_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});
api.interceptors.response.use((response) => response, (error) => {
    if (error.response?.status === 401 && localStorage.getItem("crm_token")) {
        localStorage.removeItem("crm_token");
        localStorage.removeItem("crm_user");
        if (window.location.pathname !== "/login") window.location.assign("/login");
    }
    return Promise.reject(error);
});
const API_URL = "/leads";

export const getLeads = async (params = {}) => {
    const response = await api.get(API_URL, { params });
    return response.data;
};

export const updateLeadStage = async (leadId, stage) => {
    const response = await api.patch(
        `${API_URL}/${leadId}/stage`,
        {
            stage: stage,
        }
    );

    return response.data;
};
