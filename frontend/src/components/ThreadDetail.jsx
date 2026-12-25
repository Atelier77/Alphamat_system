import { useEffect, useState } from "react";
import {
  ArrowLeft,
  Loader2,
  Sparkles,
  MessageSquare,
  Send,
  User,
  Bot,
} from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";
import Toast from './Toast';

const CATEGORY_COLORS = {
  "Линейная алгебра": "bg-blue-100 text-blue-700",
  "Математический анализ": "bg-purple-100 text-purple-700",
  "Теория вероятностей": "bg-green-100 text-green-700",
  "Дифференциальные уравнения": "bg-orange-100 text-orange-700",
  "Дискретная математика": "bg-pink-100 text-pink-700",
};

function formatDate(iso) {
  if (!iso) return "";
  try {
    const normalized = iso.replace(/(\.\d{3})\d+/, "$1");
    const date = new Date(normalized);
    if (isNaN(date.getTime())) return iso;
    return date.toLocaleString("ru-RU", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}

export default function ThreadDetail({ thread, onBack, onCommentAdded }) {
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [content, setContent] = useState("");
  const [sending, setSending] = useState(false);
  const [toast, setToast] = useState(null);

  const accessToken = useAuthStore((s) => s.accessToken);
  const openModal = useAuthStore((s) => s.openModal);

  useEffect(() => {
    loadComments();
  }, [thread.id]);

  const loadComments = async () => {
    setLoading(true);
    try {
      const res = await api.get(`/forum/threads/${thread.id}/comments`);
      setComments(res.data || []);
    } catch {
      setError("Не удалось загрузить комментарии");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!content.trim()) return;
    setSending(true);
    setError("");
    try {
      const res = await api.post(`/forum/threads/${thread.id}/comments`, {
        content: content.trim(),
      });
      const newComment = res.data.comment || res.data;
      setComments((prev) => [...prev, newComment]);
      setContent("");
      onCommentAdded?.(thread.id);

      if (res.data.granted_achievements?.length > 0) {
        const names = res.data.granted_achievements.map(a => a.name).join(", ");
        setToast(names);
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось отправить комментарий");
    } finally {
      setSending(false);
    }
  };

  const colorClass =
    CATEGORY_COLORS[thread.category] || "bg-slate-100 text-slate-700";

  const aiComments = comments.filter((c) => c.is_ai_generated);
  const userComments = comments.filter((c) => !c.is_ai_generated);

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
          <h1 className="text-2xl font-bold leading-tight">{thread.title}</h1>
          <p className="text-xs text-slate-500">
            {thread.author_display_name || thread.author_username} ·{" "}
            {formatDate(thread.created_at)}
          </p>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-3 flex items-center justify-between gap-2">
          <span className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <User size={16} className="text-slate-400" />
            {thread.author_username}
          </span>
          {thread.category && (
            <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${colorClass}`}>
              {thread.category}
            </span>
          )}
        </div>
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-800">
          {thread.description}
        </p>
      </div>

      {aiComments.length > 0 && (
        <div className="rounded-xl border border-brand-200 bg-gradient-to-br from-brand-50 to-indigo-50 p-6">
          <div className="mb-3 flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-600 text-white">
              <Bot size={16} />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-brand-900">
                Решение от AI
              </h2>
              <p className="text-xs text-brand-600">llama3.2_ai · сгенерировано автоматически</p>
            </div>
            <Sparkles size={16} className="ml-auto text-brand-500" />
          </div>
          {aiComments.map((c) => (
            <div
              key={c.id}
              className="whitespace-pre-wrap text-sm leading-relaxed text-slate-800"
            >
              {c.content}
            </div>
          ))}
        </div>
      )}

      <div className="space-y-3">
        <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-700">
          <MessageSquare size={16} />
          Ответы сообщества ({userComments.length})
        </h2>

        {loading ? (
          <div className="flex items-center justify-center py-10">
            <Loader2 className="h-6 w-6 animate-spin text-brand-600" />
          </div>
        ) : userComments.length === 0 ? (
          <div className="rounded-xl border-2 border-dashed border-slate-200 py-10 text-center">
            <p className="text-sm text-slate-500">Пока нет ответов</p>
            <p className="mt-1 text-xs text-slate-400">
              Будьте первым, кто поможет
            </p>
          </div>
        ) : (
          <ul className="space-y-3">
            {userComments.map((c) => (
              <li
                key={c.id}
                className="rounded-xl border border-slate-200 bg-white p-4"
              >
                <div className="mb-2 flex items-center gap-2 text-xs text-slate-500">
                  <span className="flex h-6 w-6 items-center justify-center rounded-full bg-slate-100">
                    <User size={12} />
                  </span>
                  <span className="font-medium text-slate-700">
                    {c.author_username}
                  </span>
                  <span>·</span>
                  <span>{formatDate(c.created_at)}</span>
                </div>
                <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-800">
                  {c.content}
                </p>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        {accessToken ? (
          <form onSubmit={handleSubmit} className="space-y-3">
            <label className="block text-sm font-medium text-slate-700">
              Ваш ответ
            </label>
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              required
              minLength={1}
              maxLength={5000}
              rows={4}
              placeholder="Опишите решение или дополните обсуждение..."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
            />
            {error && (
              <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
                {error}
              </div>
            )}
            <button
              type="submit"
              disabled={sending || !content.trim()}
              className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-brand-700 disabled:opacity-60"
            >
              {sending ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  Отправляем...
                </>
              ) : (
                <>
                  <Send size={16} />
                  Отправить
                </>
              )}
            </button>
          </form>
        ) : (
          <div className="flex flex-col items-center gap-3 py-4 text-center">
            <p className="text-sm text-slate-500">
              Войдите, чтобы ответить на вопрос
            </p>
            <button
              onClick={openModal}
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-brand-700"
            >
              Войти
            </button>
          </div>
        )}
      </div>
      {toast && <Toast message={toast} onClose={() => setToast(null)} />}
    </div>
  );
}
