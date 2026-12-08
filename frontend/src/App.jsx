import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Header from "./components/Header";
import BottomNav from "./components/BottomNav";
import LoginModal from "./components/LoginModal";
import ForumPage from "./pages/ForumPage";
import LessonsPage from "./pages/LessonsPage";
import AchievementsPage from "./pages/AchievementsPage";

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen pb-20 pt-16">
        <Header />

        <main className="mx-auto max-w-5xl px-4 py-6">
          <Routes>
            <Route path="/" element={<Navigate to="/lessons" replace />} />
            <Route path="/forum" element={<ForumPage />} />
            <Route path="/lessons" element={<LessonsPage />} />
            <Route path="/achievements" element={<AchievementsPage />} />
          </Routes>
        </main>

        <BottomNav />
        <LoginModal />
      </div>
    </BrowserRouter>
  );
}