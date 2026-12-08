import { BookOpen } from "lucide-react";

export default function LessonsPage() {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-600">
        <BookOpen size={32} />
      </div>
      <h1 className="text-2xl font-bold">Уроки</h1>
      <p className="mt-2 max-w-md text-slate-500">
        Курсы, темы и уроки с AI-генерацией заданий.
      </p>
    </div>
  );
}