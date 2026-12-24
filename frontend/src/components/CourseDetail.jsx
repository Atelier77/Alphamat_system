import { ArrowLeft, CheckCircle, PlayCircle, ListChecks } from "lucide-react";

export default function CourseDetail({ course, completedIds, onBack, onSelectLesson }) {
  const topics = course.topics || [];
  const allLessons = topics.flatMap((t) => t.lessons || []);
  const done = allLessons.filter((l) => completedIds.has(String(l.id))).length;
  const pct = allLessons.length ? Math.round((done / allLessons.length) * 100) : 0;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onBack}
          className="rounded-lg p-2 text-slate-600 transition hover:bg-slate-100"
        >
          <ArrowLeft size={20} />
        </button>
        <div>
          <h1 className="text-2xl font-bold">{course.title}</h1>
          <p className="text-sm text-slate-500">{course.description}</p>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <div className="mb-2 flex items-center justify-between text-sm">
          <span className="flex items-center gap-2 font-medium text-slate-700">
            <ListChecks size={16} className="text-brand-600" />
            Прогресс курса
          </span>
          <span className="text-slate-500">
            {done} из {allLessons.length} пройдено
          </span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className={`h-full rounded-full transition-all ${
              pct === 100 ? "bg-green-500" : "bg-brand-500"
            }`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      {topics.length === 0 ? (
        <p className="text-sm text-slate-500">В курсе пока нет уроков.</p>
      ) : (
        <div className="space-y-6">
          {topics.map((topic, ti) => (
            <div key={topic.id}>
              <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
                Тема {ti + 1}: {topic.title}
              </h2>
              <ul className="space-y-2">
                {(topic.lessons || []).map((lesson) => {
                  const isDone = completedIds.has(String(lesson.id));
                  return (
                    <li key={lesson.id}>
                      <button
                        onClick={() =>
                          onSelectLesson({ id: lesson.id, title: lesson.title })
                        }
                        className={`group flex w-full items-center gap-3 rounded-xl border p-4 text-left transition ${
                          isDone
                            ? "border-green-200 bg-green-50/50 hover:bg-green-50"
                            : "border-slate-200 bg-white hover:border-brand-300 hover:shadow-sm"
                        }`}
                      >
                        <span
                          className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
                            isDone
                              ? "bg-green-100 text-green-600"
                              : "bg-slate-100 text-slate-400 group-hover:bg-brand-50 group-hover:text-brand-600"
                          }`}
                        >
                          {isDone ? <CheckCircle size={18} /> : <PlayCircle size={18} />}
                        </span>
                        <span className="flex-1">
                          <span className="block text-sm font-medium text-slate-800">
                            {lesson.title}
                          </span>
                          {isDone && (
                            <span className="text-xs text-green-600">Пройдено</span>
                          )}
                        </span>
                        <span className="text-xs text-slate-400">
                          Урок {lesson.order_index}
                        </span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
