import { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Header from "./components/Header";
import BottomNav from "./components/BottomNav";
import LoginModal from "./components/LoginModal";
import ForumPage from "./pages/ForumPage";
import LessonsPage from "./pages/LessonsPage";
import AchievementsPage from "./pages/AchievementsPage";
import ProfilePage from "./pages/ProfilePage";
import { api } from "./api/client";
import { useAuthStore } from "./store/authStore";

export default function App() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const user = useAuthStore((s) => s.user);
  const setUser = useAuthStore((s) => s.setUser);

  useEffect(() => {
    if (accessToken && !user) {
      api.get("/auth/me")
        .then((res) => setUser(res.data))
        .catch(() => useAuthStore.getState().logout());
    }
  }, [accessToken, user, setUser]);

  return (
    <BrowserRouter>
      <div className="min-h-screen pb-20 pt-16">
        <Header />
        <main className="mx-auto max-w-5xl px-4 py-6">
          <Routes>
            <Route path="/" element={<Navigate to="/forum" replace />} />
            <Route path="/forum" element={<ForumPage />} />
            <Route path="/lessons" element={<LessonsPage />} />
            <Route path="/achievements" element={<AchievementsPage />} />
            <Route path="/profile" element={<ProfilePage />} />
          </Routes>
        </main>
        <BottomNav />
        <LoginModal />
      </div>
    </BrowserRouter>
  );
}