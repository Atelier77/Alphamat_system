import { MessageSquare } from "lucide-react";

export default function ForumPage() {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-brand-50 text-brand-600">
        <MessageSquare size={32} />
      </div>
      <h1 className="text-2xl font-bold">Форум</h1>
      <p className="mt-2 max-w-md text-slate-500">
        Задавайте вопросы по высшей математике и получайте AI-решения.
      </p>
    </div>
  );
}