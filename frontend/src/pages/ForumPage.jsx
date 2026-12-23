import { useEffect, useState } from "react";
import { MessageSquare, Plus, Loader2 } from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";

export default function ForumPage() {
  const [threads, setThreads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { openModal } = useAuthStore();

  useEffect(() => {
    loadThreads();
  }, []);

  const loadThreads = async () => {
    try {
      const res = await api.get("/forum/threads?page=1&limit=20");
      setThreads(res.data.threads || []);
    } catch (err) {
      setError("Не удалось загрузить треды");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateThread = (newThread) => {
    setThreads([newThread, ...threads]);
    setIsModalOpen(false);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Форум</h1>
          <p className="text-sm text-slate-500">
            Задавайте вопросы по высшей математике
          </p>
        </div>
        <button
          onClick={() => {
            if (!useAuthStore.getState().accessToken) {
              openModal();
            } else {
              setIsModalOpen(true);
            }
          }}
          className="flex items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 active:scale-95"
        >
          <Plus size={16} />
          Новый тред
        </button>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}

      {threads.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 py-16 text-center">
          <MessageSquare className="mb-3 h-12 w-12 text-slate-300" />
          <p className="text-sm text-slate-500">Пока нет тредов</p>
          <p className="mt-1 text-xs text-slate-400">
            Будьте первым, кто задаст вопрос!
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {threads.map((thread) => (
            <ThreadCard key={thread.id} thread={thread} />
          ))}
        </div>
      )}

      {isModalOpen && (
        <CreateThreadModal
          onClose={() => setIsModalOpen(false)}
          onSuccess={handleCreateThread}
        />
      )}
    </div>
  );
}

function ThreadCard({ thread }) {
  const categoryColors = {
    "Линейная алгебра": "bg-blue-100 text-blue-700",
    "Математический анализ": "bg-purple-100 text-purple-700",
    "Теория вероятностей": "bg-green-100 text-green-700",
    "Дифференциальные уравнения": "bg-orange-100 text-orange-700",
    "Дискретная математика": "bg-pink-100 text-pink-700",
  };

  const colorClass = categoryColors[thread.category] || "bg-slate-100 text-slate-700";

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:shadow-md">
      <div className="mb-2 flex items-start justify-between gap-3">
        <h3 className="text-base font-semibold leading-tight">{thread.title}</h3>
        {thread.category && (
          <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium ${colorClass}`}>
            {thread.category}
          </span>
        )}
      </div>
      <p className="mb-3 line-clamp-2 text-sm text-slate-600">
        {thread.description}
      </p>
      <div className="flex items-center justify-between text-xs text-slate-500">
        <span>
          Автор: <span className="font-medium">{thread.author_username}</span>
        </span>
        <span className="flex items-center gap-1">
          <MessageSquare size={12} />
          {thread.comments_count}
        </span>
      </div>
    </div>
  );
}

function CreateThreadModal({ onClose, onSuccess }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await api.post("/forum/threads", { title, description });
      onSuccess(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось создать тред");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm animate-fade-in"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl animate-slide-up"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-xl font-bold">Новый тред</h2>
          <button
            onClick={onClose}
            className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-100"
          >
            ✕
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium">Заголовок</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
              minLength={5}
              maxLength={200}
              placeholder="Например: Найти определитель матрицы 3x3"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
            />
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium">Описание задачи</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
              minLength={10}
              rows={5}
              placeholder="Опишите задачу подробно. AI автоматически классифицирует её и предложит решение."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
            />
          </div>

          {error && (
            <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
              {error}
            </div>
          )}

          <div className="flex gap-3">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 rounded-lg border border-slate-300 py-2.5 text-sm font-medium transition hover:bg-slate-50"
            >
              Отмена
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 rounded-lg bg-brand-600 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-700 disabled:opacity-60"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <Loader2 size={16} className="animate-spin" />
                  AI думает...
                </span>
              ) : (
                "Создать"
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}