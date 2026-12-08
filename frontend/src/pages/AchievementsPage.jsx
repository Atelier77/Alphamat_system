import { Trophy } from "lucide-react";

export default function AchievementsPage() {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-amber-50 text-amber-600">
        <Trophy size={32} />
      </div>
      <h1 className="text-2xl font-bold">Достижения</h1>
      <p className="mt-2 max-w-md text-slate-500">
        Разблокируйте награды за активность на платформе.
      </p>
    </div>
  );
}