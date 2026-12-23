import { useEffect, useState } from "react";
import { X, Loader2 } from "lucide-react";
import { api } from "../api/client";
import { useAuthStore } from "../store/authStore";

export default function LoginModal() {
  const { isModalOpen, closeModal, login } = useAuthStore();
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [verifyCode, setVerifyCode] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!isModalOpen) {
      setMode("login");
      setEmail("");
      setUsername("");
      setDisplayName("");
      setPassword("");
      setVerifyCode("");
      setError("");
      setSuccess("");
    }
  }, [isModalOpen]);

  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && closeModal();
    if (isModalOpen) window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [isModalOpen, closeModal]);

  if (!isModalOpen) return null;

  const handleLogin = async (e) => {
  e.preventDefault();
  setError("");
  setLoading(true);
  try {
    const res = await api.post("/auth/login", { username, password });
    login(res.data);

    try {
      const meRes = await api.get("/auth/me");
      useAuthStore.getState().setUser(meRes.data);
    } catch {
    }
  } catch (err) {
    setError(err.response?.data?.detail || "Не удалось войти. Проверьте данные.");
  } finally {
    setLoading(false);
  }
};

  const handleRegister = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/auth/register", {
        username,
        email,
        display_name: displayName,
        password,
      });
      setSuccess("Код верификации отправлен на почту. Введите его ниже.");
      setMode("verify");
    } catch (err) {
      const detail = err.response?.data?.detail;
      const errors = err.response?.data?.detail;
      if (Array.isArray(errors)) {
        setError(errors.map((e) => e.msg).join("; "));
      } else {
        setError(detail || "Не удалось зарегистрироваться.");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleVerify = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await api.post("/auth/verify", { email, code: verifyCode });
      setSuccess("Email подтверждён! Теперь войдите в аккаунт.");
      setMode("login");
      setUsername("");
      setPassword("");
    } catch (err) {
      setError(err.response?.data?.detail || "Неверный или просроченный код.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm animate-fade-in"
      onClick={closeModal}
    >
      <div
        className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl animate-slide-up"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-xl font-bold">
            {mode === "login" && "Вход в AlphaMat"}
            {mode === "register" && "Регистрация"}
            {mode === "verify" && "Подтверждение email"}
          </h2>
          <button
            onClick={closeModal}
            className="rounded-lg p-1 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
            aria-label="Закрыть"
          >
            <X size={20} />
          </button>
        </div>

        {mode === "login" && (
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                placeholder="your_username"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Пароль
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="••••••••"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            {error && (
              <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-brand-600 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 disabled:opacity-60 active:scale-[0.98]"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <Loader2 size={16} className="animate-spin" />
                  Входим...
                </span>
              ) : (
                "Войти"
              )}
            </button>

            <p className="text-center text-sm text-slate-500">
              Нет аккаунта?{" "}
              <button
                type="button"
                onClick={() => setMode("register")}
                className="font-medium text-brand-600 hover:underline"
              >
                Зарегистрироваться
              </button>
            </p>
          </form>
        )}

        {/* ====== РЕГИСТРАЦИЯ ====== */}
        {mode === "register" && (
          <form onSubmit={handleRegister} className="space-y-4">
            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                pattern="[a-z0-9_]{3,32}"
                title="Только lowercase буквы, цифры и underscore, 3-32 символа"
                placeholder="your_username"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Email
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="you@example.com"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Отображаемое имя
              </label>
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                required
                minLength={1}
                maxLength={100}
                placeholder="Иван Иванов"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Пароль (мин. 8 символов)
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={8}
                maxLength={128}
                placeholder="••••••••"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            {error && (
              <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-brand-600 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 disabled:opacity-60 active:scale-[0.98]"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <Loader2 size={16} className="animate-spin" />
                  Регистрируем...
                </span>
              ) : (
                "Зарегистрироваться"
              )}
            </button>

            <p className="text-center text-sm text-slate-500">
              Уже есть аккаунт?{" "}
              <button
                type="button"
                onClick={() => setMode("login")}
                className="font-medium text-brand-600 hover:underline"
              >
                Войти
              </button>
            </p>
          </form>
        )}

        {mode === "verify" && (
          <form onSubmit={handleVerify} className="space-y-4">
            <p className="text-sm text-slate-600">
              Мы отправили 6-значный код на <strong>{email}</strong>.
              Введите его ниже.
            </p>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Код верификации
              </label>
              <input
                type="text"
                value={verifyCode}
                onChange={(e) => setVerifyCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                required
                pattern="\d{6}"
                placeholder="123456"
                maxLength={6}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-center text-lg font-mono tracking-widest outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            {error && (
              <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
                {error}
              </div>
            )}

            {success && (
              <div className="rounded-lg bg-green-50 px-3 py-2 text-sm text-green-600">
                {success}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-brand-600 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 disabled:opacity-60 active:scale-[0.98]"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <Loader2 size={16} className="animate-spin" />
                  Проверяем...
                </span>
              ) : (
                "Подтвердить"
              )}
            </button>

            <p className="text-center text-sm text-slate-500">
              <button
                type="button"
                onClick={() => setMode("login")}
                className="font-medium text-brand-600 hover:underline"
              >
                Вернуться ко входу
              </button>
            </p>
          </form>
        )}
      </div>
    </div>
  );
}