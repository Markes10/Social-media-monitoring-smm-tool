import React from "react";
import { BrowserRouter as Router, Route, Routes, Navigate } from "react-router-dom";
import ThemeProviderWrapper from "./context/ThemeContext";
import { CssBaseline, Box } from "@mui/material";
import Sidebar from "./components/Sidebar";

// Pages
import Dashboard from "./pages/Dashboard";
import SentimentAnalysisScreen from "./pages/SentimentAnalysisScreen";
import HashtagDashboard from "./pages/HashtagDashboard1-2";
import CompetitorDashboard from "./pages/CompetitorDashboard1-2";
import ReportsScreen from "./pages/ReportsScreen";
import AlertsScreen from "./pages/AlertsScreen";
import EngagementDashboard from "./pages/EngagementDashboard";
import TrendingScreen from "./pages/TrendingScreen";
import PostScheduler from "./pages/PostScheduler";
import SocialListening from "./pages/SocialListening";

const App = () => {
    return (
        <ThemeProviderWrapper>
            <CssBaseline />
            <Router>
                <Box sx={{ display: "flex" }}>
                    <Sidebar />
                    <Box component="main" sx={{ flexGrow: 1, p: 3, mt: 2 }}>
                        <Routes>
                            <Route path="/" element={<Navigate to="/dashboard" />} />
                            <Route path="/dashboard" element={<Dashboard />} />
                            <Route path="/sentiment" element={<SentimentAnalysisScreen />} />
                            <Route path="/hashtags" element={<HashtagDashboard />} />
                            <Route path="/competitors" element={<CompetitorDashboard />} />
                            <Route path="/reports" element={<ReportsScreen />} />
                            <Route path="/alerts" element={<AlertsScreen />} />
                            <Route path="/engagement" element={<EngagementDashboard />} />
                            <Route path="/trending" element={<TrendingScreen />} />
                            <Route path="/scheduler" element={<PostScheduler />} />
                            <Route path="/listening" element={<SocialListening />} />
                        </Routes>
                    </Box>
                </Box>
            </Router>
        </ThemeProviderWrapper>
    );
};

export default App;
