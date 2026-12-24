import { Lock, CheckCircle, Trophy } from "lucide-react";


export default function AchievementCard({ achievement, unlocked }) {
  const icon = achievement.icon_url || "🏆";

  return (
    <div
      className={`relative rounded-xl border p-5 transition ${
        unlocked
          ? "border-brand-200 bg-gradient-to-br from-brand-50 to-white shadow-sm hover:shadow-md"
          : "border-slate-200 bg-slate-50 opacity-75"
      }`}
    >
      <div className="mb-3 flex items-start justify-between">
        <div
          className={`flex h-12 w-12 items-center justify-center rounded-lg text-2xl ${
            unlocked ? "bg-white shadow-sm" : "bg-slate-200 grayscale"
          }`}
        >
          {icon}
        </div>
        {unlocked ? (
          <CheckCircle size={20} className="text-green-500" />
        ) : (
          <Lock size={20} className="text-slate-400" />
        )}
      </div>

      <h3 className="mb-1 text-base font-semibold text-slate-900">
        {achievement.name}
      </h3>

      <p className="mb-3 text-sm text-slate-600 line-clamp-2">
        {achievement.description}
      </p>

      <div className="flex items-center gap-2 text-xs">
        {unlocked ? (
          <span className="flex items-center gap-1 font-medium text-green-600">
            <Trophy size={12} />
            Получено
          </span>
        ) : (
          <span className="text-slate-500">
            Требуется: {achievement.trigger_count}×{" "}
            {achievement.trigger_event?.replace("_", " ")}
          </span>
        )}
      </div>

      {unlocked && achievement.unlocked_at && (
        <p className="mt-2 text-xs text-slate-400">
          {new Date(achievement.unlocked_at).toLocaleDateString("ru-RU", {
            day: "numeric",
            month: "long",
            year: "numeric",
          })}
        </p>
      )}
    </div>
  );
}
