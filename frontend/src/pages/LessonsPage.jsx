import { useEffect, useState } from "react";
import { BookOpen, Loader2 } from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";
import CourseCard from "../components/CourseCard";
import CourseDetail from "../components/CourseDetail";
import LessonView from "../components/LessonView";

const CATEGORIES = [
  { id: "linear_algebra", label: "Линейная алгебра" },
  { id: "math_analysis", label: "Математический анализ" },
  { id: "probability", label: "Теория вероятностей" },
  { id: "differential_equations", label: "Дифференциальные уравнения" },
  { id: "discrete_math", label: "Дискретная математика" },
];

export default function LessonsPage() {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [selectedLesson, setSelectedLesson] = useState(null);
  const [completedIds, setCompletedIds] = useState(new Set());

  const accessToken = useAuthStore((s) => s.accessToken);

  useEffect(() => {
    loadCourses();
    if (accessToken) loadProgress();
  }, [accessToken]);

  const loadCourses = async () => {
    try {
      const res = await api.get("/lessons/courses");
      setCourses(res.data || []);
    } catch {
      setError("Не удалось загрузить курсы");
    } finally {
      setLoading(false);
    }
  };

  const loadProgress = async () => {
    try {
      const res = await api.get("/lessons/me/progress");
      setCompletedIds(new Set((res.data || []).map(String)));
    } catch {
    }
  };

  const markCompleted = (lessonId) => {
    setCompletedIds((prev) => new Set([...prev, String(lessonId)]));
  };

  const filteredCourses = selectedCategory
    ? courses.filter((c) => c.category === selectedCategory)
    : courses;

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  if (selectedLesson) {
    return (
      <LessonView
        lesson={selectedLesson}
        onBack={() => setSelectedLesson(null)}
        onCompleted={markCompleted}
      />
    );
  }

  if (selectedCourse) {
    return (
      <CourseDetail
        course={selectedCourse}
        completedIds={completedIds}
        onBack={() => setSelectedCourse(null)}
        onSelectLesson={setSelectedLesson}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Уроки</h1>
        <p className="text-sm text-slate-500">
          Курсы по высшей математике с AI-генерацией заданий
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setSelectedCategory(null)}
          className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
            !selectedCategory
              ? "bg-brand-600 text-white"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200"
          }`}
        >
          Все
        </button>
        {CATEGORIES.map((cat) => (
          <button
            key={cat.id}
            onClick={() => setSelectedCategory(cat.id)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
              selectedCategory === cat.id
                ? "bg-brand-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">{error}</div>
      )}

      {filteredCourses.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 py-16 text-center">
          <BookOpen className="mb-3 h-12 w-12 text-slate-300" />
          <p className="text-sm text-slate-500">
            {selectedCategory ? "Нет курсов в этой категории" : "Пока нет курсов"}
          </p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filteredCourses.map((course) => (
            <CourseCard
              key={course.id}
              course={course}
              completedIds={completedIds}
              onStart={() => setSelectedCourse(course)}
            />
          ))}
        </div>
      )}
    </div>
  );
}