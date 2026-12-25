import { useEffect } from "react";
import { Trophy, X } from "lucide-react";

export default function Toast({ message, onClose }) {
  useEffect(() => {
    const timer = setTimeout(onClose, 5000);
    return () => clearTimeout(timer);
  }, [onClose]);

  return (
    <div className="fixed bottom-24 left-1/2 z-50 -translate-x-1/2 animate-[slide-up_0.3s_ease-out]">
      <div className="flex items-center gap-3 rounded-xl border border-brand-200 bg-white px-5 py-4 shadow-2xl">
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-brand-100 text-2xl">
          <Trophy className="text-brand-600" size={24} />
        </div>
        <div>
          <p className="text-sm font-semibold text-slate-900">Новое достижение!</p>
          <p className="text-xs text-slate-600">{message}</p>
        </div>
        <button
          onClick={onClose}
          className="ml-2 rounded-lg p-1 text-slate-400 transition hover:bg-slate-100"
        >
          <X size={16} />
        </button>
      </div>
    </div>
  );
}
