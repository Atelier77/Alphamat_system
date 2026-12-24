import { BookOpen, Clock } from "lucide-react";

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

export default function CourseCard({ course, onSelectLesson }) {
  const colorClass = CATEGORY_COLORS[course.category] || "bg-slate-100 text-slate-700";
  const categoryLabel = CATEGORY_LABELS[course.category] || course.category;

  const allLessons = course.topics?.flatMap(t => t.lessons || []) || [];
  const firstLesson = allLessons[0];

  const handleStart = () => {
    if (firstLesson) {
      onSelectLesson({
        id: firstLesson.id,
        title: firstLesson.title,
        theory: "Теория загружается...",
        topic_id: allLessons[0]?.topic_id,
      });
    }
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">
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

      <div className="flex items-center justify-between text-xs text-slate-500">
        <span className="flex items-center gap-1">
          <BookOpen size={12} />
          {allLessons.length} уроков
        </span>
        <button
          onClick={handleStart}
          disabled={!firstLesson}
          className="font-medium text-brand-600 hover:underline disabled:opacity-50"
        >
          Начать →
        </button>
      </div>
    </div>
  );
}