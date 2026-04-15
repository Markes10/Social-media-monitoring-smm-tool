import axios from "axios";

const API_URL = process.env.REACT_APP_API_URL || "http://localhost:8000/api";

const api = axios.create({
    baseURL: API_URL,
    timeout: 30000,
    headers: {
        "Content-Type": "application/json",
    },
});

// Add auth token to requests if available
api.interceptors.request.use((config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// ─── Social Media Posts ─────────────────────────────────────────────────────
export const fetchPosts = async (platform = "", startDate = "", endDate = "") => {
    const params = {};
    if (platform) params.platform = platform;
    if (startDate && endDate) {
        params.start_date = startDate;
        params.end_date = endDate;
    }
    const response = await api.get("/posts", { params });
    return response.data;
};

// ─── Sentiment Analysis ─────────────────────────────────────────────────────
export const analyzeSentiment = async (text = "Default text for analysis") => {
    const response = await api.get("/analyze", { params: { text } });
    return response.data;
};

// ─── Hashtags ───────────────────────────────────────────────────────────────
export const fetchTrendingHashtags = async (platform = "", startDate = "", endDate = "") => {
    const params = {};
    if (platform) params.platform = platform;
    if (startDate && endDate) {
        params.start_date = startDate;
        params.end_date = endDate;
    }
    const response = await api.get("/hashtags", { params });
    return response.data;
};

// ─── Keyword Analysis ───────────────────────────────────────────────────────
export const fetchKeywordAnalysis = async (keyword) => {
    const response = await api.get("/keyword-analysis", { params: { keyword } });
    return response.data;
};

// ─── Competitor Analysis ────────────────────────────────────────────────────
export const fetchCompetitorData = async (brands, startDate = "", endDate = "") => {
    const params = { brands: brands.join(",") };
    if (startDate && endDate) {
        params.start_date = startDate;
        params.end_date = endDate;
    }
    const response = await api.get("/competitor-analysis", { params });
    return response.data;
};

// ─── Analytics ──────────────────────────────────────────────────────────────
export const fetchAnalyticsSummary = async () => {
    const response = await api.get("/analytics/summary");
    return response.data;
};

export const fetchSentimentTrends = async (days = 7) => {
    const response = await api.get("/analytics/sentiment-trends", { params: { days } });
    return response.data;
};

export const fetchBestPerformingPosts = async (limit = 5) => {
    const response = await api.get("/analytics/best-performing-posts", { params: { limit } });
    return response.data;
};

// ─── Reports ────────────────────────────────────────────────────────────────
export const downloadReport = async () => {
    const response = await api.get("/generate-report", { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "SMM_Report.pdf");
    document.body.appendChild(link);
    link.click();
    link.remove();
};

// ─── Post Scheduling ────────────────────────────────────────────────────────
export const schedulePost = async (content, platform, scheduledTime, agencyId = null) => {
    const response = await api.post("/schedule-post", {
        content, platform, scheduled_time: scheduledTime, agency_id: agencyId,
    });
    return response.data;
};

export const fetchScheduledPosts = async (status = "") => {
    const params = {};
    if (status) params.status = status;
    const response = await api.get("/scheduled-posts", { params });
    return response.data;
};

// ─── Content Moderation ─────────────────────────────────────────────────────
export const moderateContent = async (content) => {
    const response = await api.post("/moderate", { content });
    return response.data;
};

// ─── Authentication ─────────────────────────────────────────────────────────
export const login = async (username, password) => {
    const response = await api.post("/auth/login", { username, password });
    if (response.data.access_token) {
        localStorage.setItem("access_token", response.data.access_token);
    }
    return response.data;
};

export const register = async (username, password, agencyId = null, role = "user") => {
    const response = await api.post("/auth/register", {
        username, password, agency_id: agencyId, role,
    });
    return response.data;
};

// ─── Health Check ───────────────────────────────────────────────────────────
export const healthCheck = async () => {
    const response = await axios.get(`${API_URL.replace("/api", "")}/health`);
    return response.data;
};

export default api;
