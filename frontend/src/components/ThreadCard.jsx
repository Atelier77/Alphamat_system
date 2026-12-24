import { MessageSquare } from "lucide-react";

const CATEGORY_COLORS = {
  "Линейная алгебра": "bg-blue-100 text-blue-700",
  "Математический анализ": "bg-purple-100 text-purple-700",
  "Теория вероятностей": "bg-green-100 text-green-700",
  "Дифференциальные уравнения": "bg-orange-100 text-orange-700",
  "Дискретная математика": "bg-pink-100 text-pink-700",
};

export default function ThreadCard({ thread, onSelect }) {
  const colorClass =
    CATEGORY_COLORS[thread.category] || "bg-slate-100 text-slate-700";

  return (
    <div
      onClick={() => onSelect(thread)}
      className="cursor-pointer rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-brand-300 hover:shadow-md"
    >
      <div className="mb-2 flex items-start justify-between gap-3">
        <h3 className="text-base font-semibold leading-tight">{thread.title}</h3>
        {thread.category && (
          <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium ${colorClass}`}>
            {thread.category}
          </span>
        )}
      </div>
      <p className="mb-3 line-clamp-2 text-sm text-slate-600">{thread.description}</p>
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
