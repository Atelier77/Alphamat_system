import { useEffect, useState } from "react";
import {
  User,
  Mail,
  BookOpen,
  Trophy,
  MessageSquare,
  FileText,
  Loader2,
  LogOut,
} from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";

export default function ProfilePage() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);
  const accessToken = useAuthStore((s) => s.accessToken);

  const [stats, setStats] = useState({
    lessons: 0,
    achievements: 0,
    threads: 0,
    comments: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadStats();
  }, [accessToken]);

  const loadStats = async () => {
    if (!accessToken) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const [progressRes, achievementsRes, forumStatsRes] = await Promise.all([
        api.get("/lessons/me/progress").catch(() => ({ data: [] })),
        api.get("/achievements/me").catch(() => ({ data: [] })),
        api.get("/forum/me/stats").catch(() => ({ data: { threads_count: 0, comments_count: 0 } })),
      ]);

      setStats({
        lessons: (progressRes.data || []).length,
        achievements: (achievementsRes.data || []).length,
        threads: forumStatsRes.data?.threads_count || 0,
        comments: forumStatsRes.data?.comments_count || 0,
      });
    } catch {
      setError("Не удалось загрузить статистику");
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    window.location.href = "/forum";
  };

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <User className="mb-3 h-12 w-12 text-slate-300" />
        <p className="text-sm text-slate-500">Войдите, чтобы увидеть профиль</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  const statCards = [
    {
      label: "Пройдено уроков",
      value: stats.lessons,
      icon: BookOpen,
      color: "bg-blue-100 text-blue-600",
    },
    {
      label: "Достижений",
      value: stats.achievements,
      icon: Trophy,
      color: "bg-amber-100 text-amber-600",
    },
    {
      label: "Создано тредов",
      value: stats.threads,
      icon: FileText,
      color: "bg-purple-100 text-purple-600",
    },
    {
      label: "Комментариев",
      value: stats.comments,
      icon: MessageSquare,
      color: "bg-green-100 text-green-600",
    },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-gradient-to-br from-brand-50 via-white to-indigo-50 p-6">
        <div className="flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-brand-700 text-2xl font-bold text-white shadow-lg">
            {(user.display_name || user.username || "?")[0].toUpperCase()}
          </div>
          <div className="flex-1">
            <h1 className="text-xl font-bold text-slate-900">
              {user.display_name || user.username}
            </h1>
            <p className="text-sm text-slate-500">@{user.username}</p>
            {user.email && (
              <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
                <Mail size={12} />
                {user.email}
              </p>
            )}
          </div>
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
          >
            <LogOut size={16} />
            Выйти
          </button>
        </div>
      </div>

      <div>
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
          Ваша статистика
        </h2>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {statCards.map((s) => (
            <div
              key={s.label}
              className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:shadow-md"
            >
              <div className={`mb-2 flex h-10 w-10 items-center justify-center rounded-lg ${s.color}`}>
                <s.icon size={20} />
              </div>
              <p className="text-2xl font-bold text-slate-900">{s.value}</p>
              <p className="text-xs text-slate-500">{s.label}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
          Аккаунт
        </h2>
        <div className="space-y-2 text-sm">
          <div className="flex items-center justify-between">
            <span className="text-slate-600">Роль</span>
            <span className="rounded-full bg-brand-100 px-2.5 py-0.5 text-xs font-medium capitalize text-brand-700">
              {user.role || "user"}
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-600">Email подтверждён</span>
            <span
              className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                user.is_verified
                  ? "bg-green-100 text-green-700"
                  : "bg-slate-100 text-slate-500"
              }`}
            >
              {user.is_verified ? "Да" : "Нет"}
            </span>
          </div>
        </div>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}
    </div>
  );
}
