import { GraduationCap } from "lucide-react";
import { useAuthStore } from "../store/authStore";

export default function Header() {
  const { user, openModal, logout } = useAuthStore();

  return (
    <header className="fixed top-0 left-0 right-0 z-40 border-b border-slate-200 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-md">
            <GraduationCap size={20} />
          </div>
          <span className="text-lg font-bold tracking-tight">AlphaMat</span>
        </div>

        {user ? (
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-600 sm:block">
              {user.display_name || user.username}
            </span>
            <button
              onClick={logout}
              className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
            >
              Выйти
            </button>
          </div>
        ) : (
          <button
            onClick={openModal}
            className="rounded-lg bg-brand-600 px-4 py-1.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 active:scale-95"
          >
            Войти
          </button>
        )}
      </div>
    </header>
  );
}