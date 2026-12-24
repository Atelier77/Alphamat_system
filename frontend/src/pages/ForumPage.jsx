import { useEffect, useState } from "react";
import { MessageSquare, Plus, Loader2 } from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";
import ThreadCard from "../components/ThreadCard";
import ThreadDetail from "../components/ThreadDetail";

export default function ForumPage() {
  const [threads, setThreads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedThread, setSelectedThread] = useState(null);

  const openModal = useAuthStore((s) => s.openModal);

  useEffect(() => {
    loadThreads();
  }, []);

  const loadThreads = async () => {
    try {
      const res = await api.get("/forum/threads?page=1&limit=20");
      setThreads(res.data.threads || []);
    } catch {
      setError("Не удалось загрузить треды");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateThread = (newThread) => {
    setThreads([newThread, ...threads]);
    setIsModalOpen(false);
  };

  if (selectedThread) {
    return (
      <ThreadDetail
        thread={selectedThread}
        onBack={() => setSelectedThread(null)}
        onCommentAdded={(threadId) => {
          setThreads((prev) =>
            prev.map((t) =>
              t.id === threadId ? { ...t, comments_count: t.comments_count + 1 } : t
            )
          );
        }}
      />
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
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
            <ThreadCard
              key={thread.id}
              thread={thread}
              onSelect={setSelectedThread}
            />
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
