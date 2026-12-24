import { useEffect, useState } from "react";
import { ArrowLeft, Loader2, Sparkles, CheckCircle, BookOpen, Lock } from "lucide-react";
import { api } from "../api/client";
import ExerciseModal from "./ExerciseModal";

export default function LessonView({ lesson, onBack, onCompleted }) {
  const [fullLesson, setFullLesson] = useState(null);
  const [loading, setLoading] = useState(true);
  const [exercise, setExercise] = useState(null);
  const [exerciseLoading, setExerciseLoading] = useState(false);
  const [verifiedResult, setVerifiedResult] = useState(null);
  const [completed, setCompleted] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    loadLesson();
  }, [lesson.id]);

  const loadLesson = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.get(`/lessons/${lesson.id}`);
      setFullLesson(res.data);
    } catch (err) {
      setError("Не удалось загрузить урок");
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateExercise = async (difficulty = "medium") => {
    setExerciseLoading(true);
    setError("");
    setVerifiedResult(null);
    try {
      const res = await api.post(`/lessons/${lesson.id}/exercise`, { difficulty });
      setExercise(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось сгенерировать задание");
    } finally {
      setExerciseLoading(false);
    }
  };

  const handleVerified = (result) => {
    setVerifiedResult(result);
  };

  const handleComplete = async () => {
    try {
      await api.post(`/lessons/${lesson.id}/complete`);
      setCompleted(true);
      onCompleted?.(lesson.id);
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось отметить урок");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  if (!fullLesson) {
    return <div className="text-center text-red-600">{error}</div>;
  }

  const canComplete = verifiedResult?.is_correct === true;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onBack}
          className="rounded-lg p-2 text-slate-600 transition hover:bg-slate-100"
        >
          <ArrowLeft size={20} />
        </button>
        <div>
          <h1 className="text-2xl font-bold">{fullLesson.title}</h1>
          <p className="text-sm text-slate-500">Урок по высшей математике</p>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-4 flex items-center gap-2">
          <BookOpen className="text-brand-600" size={20} />
          <h2 className="text-lg font-semibold">Теория</h2>
        </div>
        <div className="max-w-none whitespace-pre-wrap text-sm leading-relaxed text-slate-700">
          {fullLesson.theory || "Теория урока пока не добавлена."}
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-gradient-to-br from-brand-50 to-white p-6">
        <div className="mb-4 flex items-center gap-2">
          <Sparkles className="text-brand-600" size={20} />
          <h2 className="text-lg font-semibold">AI-задание</h2>
        </div>

        {exercise ? (
          <ExerciseModal
            exercise={exercise}
            lessonId={lesson.id}
            onClose={() => setExercise(null)}
            onComplete={handleComplete}
            onVerified={handleVerified}
          />
        ) : (
          <div className="space-y-3">
            <p className="text-sm text-slate-600">
              Сгенерируйте персональное задание на основе теории урока. AI подберёт
              сложность и проверит решение.
            </p>
            <div className="flex gap-2">
              {["easy", "medium", "hard"].map((diff) => (
                <button
                  key={diff}
                  onClick={() => handleGenerateExercise(diff)}
                  disabled={exerciseLoading}
                  className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-brand-700 disabled:opacity-60"
                >
                  {diff === "easy" && "Лёгкое"}
                  {diff === "medium" && "Среднее"}
                  {diff === "hard" && "Сложное"}
                </button>
              ))}
            </div>
          </div>
        )}

        {exerciseLoading && (
          <div className="mt-4 flex items-center gap-2 text-sm text-slate-600">
            <Loader2 size={16} className="animate-spin" />
            AI генерирует задание...
          </div>
        )}

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
            {error}
          </div>
        )}
      </div>

      {completed ? (
        <div className="flex items-center gap-2 rounded-lg bg-green-50 px-4 py-3 text-sm text-green-700">
          <CheckCircle size={18} />
          Урок отмечен как пройденный!
        </div>
      ) : (
        <div className="space-y-2">
          <button
            onClick={handleComplete}
            disabled={!canComplete}
            className={`w-full rounded-lg py-3 text-sm font-semibold transition ${
              canComplete
                ? "bg-emerald-600 text-white hover:bg-emerald-700 active:scale-[0.99]"
                : "cursor-not-allowed bg-slate-200 text-slate-400"
            }`}
          >
            {canComplete ? (
              "Отметить как пройденный"
            ) : (
              <span className="flex items-center justify-center gap-2">
                <Lock size={14} />
                Сначала решите AI-задание
              </span>
            )}
          </button>
          {!canComplete && (
            <p className="text-center text-xs text-slate-400">
              {exercise
                ? verifiedResult
                  ? "Решение неверно — попробуйте ещё раз"
                  : "Введите и проверьте решение"
                : "Сгенерируйте задание и решите его"}
            </p>
          )}
        </div>
      )}
    </div>
  );
}