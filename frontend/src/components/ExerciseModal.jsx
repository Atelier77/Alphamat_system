import { useState } from "react";
import { X, Loader2, CheckCircle, XCircle } from "lucide-react";
import { api } from "../api/client";


export default function ExerciseModal({ exercise, lessonId, onClose, onComplete, onVerified }) {
  const [solution, setSolution] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleCheck = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post(`/lessons/${lessonId}/verify`, {
        exercise: exercise.exercise,
        user_solution: solution,
      });
      setResult(res.data);
      onVerified?.(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось проверить решение");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="rounded-lg bg-white p-4">
        <p className="mb-3 text-sm font-medium text-slate-700">Задание:</p>
        <p className="text-sm leading-relaxed text-slate-900">{exercise.exercise}</p>
      </div>

      <form onSubmit={handleCheck} className="space-y-3">
        <div>
          <label className="mb-1 block text-sm font-medium text-slate-700">
            Ваше решение
          </label>
          <textarea
            value={solution}
            onChange={(e) => setSolution(e.target.value)}
            required
            rows={4}
            placeholder="Опишите решение пошагово..."
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
          />
        </div>

        {result && (
          <div
            className={`rounded-lg px-3 py-2 text-sm ${
              result.is_correct ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"
            }`}
          >
            <div className="flex items-center gap-2">
              {result.is_correct ? <CheckCircle size={16} /> : <XCircle size={16} />}
              <span className="font-medium">
                {result.is_correct ? "Верно!" : "Неверно"}
              </span>
            </div>
            {result.feedback && <p className="mt-1 text-xs">{result.feedback}</p>}
          </div>
        )}

        {error && (
          <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">{error}</div>
        )}

        <div className="flex gap-2">
          <button
            type="button"
            onClick={onClose}
            className="flex-1 rounded-lg border border-slate-300 py-2 text-sm font-medium transition hover:bg-slate-50"
          >
            Другое задание
          </button>
          <button
            type="submit"
            disabled={loading}
            className="flex-1 rounded-lg bg-brand-600 py-2 text-sm font-semibold text-white transition hover:bg-brand-700 disabled:opacity-60"
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <Loader2 size={16} className="animate-spin" />
                AI проверяет...
              </span>
            ) : (
              "Проверить решение"
            )}
          </button>
        </div>
      </form>
    </div>
  );
}