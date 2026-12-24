import { BookOpen, CheckCircle } from "lucide-react";

const CATEGORY_COLORS = {
  linear_algebra: "bg-blue-100 text-blue-700",
  math_analysis: "bg-purple-100 text-purple-700",
  probability: "bg-green-100 text-green-700",
  differential_equations: "bg-orange-100 text-orange-700",
  discrete_math: "bg-pink-100 text-pink-700",
};
const CATEGORY_LABELS = {
  linear_algebra: "Линейная алгебра",
  math_analysis: "Математический анализ",
  probability: "Теория вероятностей",
  differential_equations: "Дифференциальные уравнения",
  discrete_math: "Дискретная математика",
};

export default function CourseCard({ course, completedIds, onStart }) {
  const colorClass = CATEGORY_COLORS[course.category] || "bg-slate-100 text-slate-700";
  const categoryLabel = CATEGORY_LABELS[course.category] || course.category;

  const allLessons = course.topics?.flatMap((t) => t.lessons || []) || [];
  const total = allLessons.length;
  const done = allLessons.filter((l) => completedIds.has(String(l.id))).length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  const fullyDone = total > 0 && done === total;

  return (
    <div className="flex flex-col rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">
      <div className="mb-3 flex items-start justify-between gap-2">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
          <BookOpen size={20} />
        </div>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${colorClass}`}>
          {categoryLabel}
        </span>
      </div>

      <h3 className="mb-2 text-base font-semibold leading-tight">{course.title}</h3>
      <p className="mb-4 line-clamp-2 text-sm text-slate-600">{course.description}</p>

      <div className="mb-3 mt-auto">
        <div className="mb-1 flex items-center justify-between text-xs text-slate-500">
          <span className="flex items-center gap-1">
            {fullyDone && <CheckCircle size={12} className="text-green-600" />}
            {done} / {total} уроков
          </span>
          <span className="font-medium">{pct}%</span>
        </div>
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className={`h-full rounded-full transition-all ${
              fullyDone ? "bg-green-500" : "bg-brand-500"
            }`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      <button
        onClick={onStart}
        className="w-full rounded-lg bg-brand-600 py-2 text-sm font-semibold text-white transition hover:bg-brand-700 active:scale-[0.98]"
      >
        {fullyDone ? "Повторить" : done > 0 ? "Продолжить" : "Начать"}
      </button>
    </div>
  );
}