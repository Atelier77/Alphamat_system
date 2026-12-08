import { NavLink } from "react-router-dom";
import { MessageSquare, BookOpen, Trophy } from "lucide-react";

const links = [
  { to: "/forum", label: "Форум", Icon: MessageSquare },
  { to: "/lessons", label: "Уроки", Icon: BookOpen },
  { to: "/achievements", label: "Достижения", Icon: Trophy },
];

export default function BottomNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 border-t border-slate-200 bg-white/80 backdrop-blur-md">
      <ul className="mx-auto flex max-w-lg items-center justify-around px-4 py-2">
        {links.map(({ to, label, Icon }) => (
          <li key={to}>
            <NavLink
              to={to}
              className={({ isActive }) =>
                `flex flex-col items-center gap-1 rounded-xl px-4 py-2 transition-all ${
                  isActive
                    ? "text-brand-600 bg-brand-50"
                    : "text-slate-500 hover:text-brand-600"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <Icon
                    size={22}
                    strokeWidth={isActive ? 2.5 : 2}
                    className="transition-transform group-hover:scale-110"
                  />
                  <span className="text-xs font-medium">{label}</span>
                </>
              )}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}