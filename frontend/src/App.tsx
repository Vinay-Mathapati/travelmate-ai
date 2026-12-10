import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { ExplorePage } from './pages/ExplorePage';
import { PlannerPage } from './pages/PlannerPage';
import { ChatbotPage } from './pages/ChatbotPage';
import { MapPage } from './pages/MapPage';
import { BudgetPage } from './pages/BudgetPage';
import { MyTripsPage } from './pages/MyTripsPage';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/explore" element={<ExplorePage />} />
            <Route path="/planner" element={<PlannerPage />} />
            <Route path="/assistant" element={<ChatbotPage />} />
            <Route path="/map" element={<MapPage />} />
            <Route path="/budget" element={<BudgetPage />} />
            <Route path="/my-trips" element={<MyTripsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </AuthProvider>
  );
}
