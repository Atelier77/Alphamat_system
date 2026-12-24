import { useEffect, useState } from "react";
import { Trophy, Loader2, Filter } from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";
import AchievementCard from "../components/AchievementCard";

export default function AchievementsPage() {
  const [achievements, setAchievements] = useState([]);
  const [myAchievements, setMyAchievements] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const accessToken = useAuthStore((s) => s.accessToken);

  useEffect(() => {
    loadData();
  }, [accessToken]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [allRes, myRes] = await Promise.all([
        api.get("/achievements/all"),
        accessToken ? api.get("/achievements/me").catch(() => ({ data: [] })) : Promise.resolve({ data: [] }),
      ]);
      setAchievements(allRes.data || []);
      setMyAchievements(myRes.data || []);
    } catch {
      console.error("Failed to load achievements");
    } finally {
      setLoading(false);
    }
  };

  const myIds = new Set(myAchievements.map((a) => a.achievement_id || a.id));
  const enriched = achievements.map((a) => ({
    ...a,
    unlocked: myIds.has(a.id),
  }));

  const filtered = enriched.filter((a) => {
    if (filter === "unlocked") return a.unlocked;
    if (filter === "locked") return !a.unlocked;
    return true;
  });

  const unlockedCount = enriched.filter((a) => a.unlocked).length;
  const totalCount = enriched.length;
  const progress = totalCount ? Math.round((unlockedCount / totalCount) * 100) : 0;

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Достижения</h1>
        <p className="text-sm text-slate-500">
          Выполняйте задания и получайте награды
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="mb-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Trophy className="text-brand-600" size={20} />
            <span className="font-semibold text-slate-900">Ваш прогресс</span>
          </div>
          <span className="text-sm font-medium text-slate-600">
            {unlockedCount} из {totalCount}
          </span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-gradient-to-r from-brand-500 to-brand-600 transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="mt-2 text-xs text-slate-500">{progress}% получено</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          { id: "all", label: "Все" },
          { id: "unlocked", label: "Полученные" },
          { id: "locked", label: "В процессе" },
        ].map((f) => (
          <button
            key={f.id}
            onClick={() => setFilter(f.id)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
              filter === f.id
                ? "bg-brand-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 py-16 text-center">
          <Trophy className="mb-3 h-12 w-12 text-slate-300" />
          <p className="text-sm text-slate-500">
            {filter === "unlocked"
              ? "Пока нет полученных достижений"
              : filter === "locked"
              ? "Все достижения получены!"
              : "Достижения не найдены"}
          </p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((a) => (
            <AchievementCard
              key={a.id}
              achievement={a}
              unlocked={a.unlocked}
            />
          ))}
        </div>
      )}
    </div>
  );
}
