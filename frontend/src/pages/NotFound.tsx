import { useLocation, useNavigate } from "react-router-dom";
import { Compass } from "lucide-react";

/*
 * Shown for any address that matches no route.
 *
 * Without this, React Router matched nothing and rendered an empty document:
 * a typo, an old bookmark or a link to a deleted record left the user on a
 * blank white page with no way back except the browser's Back button.
 */
export default function NotFound() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 p-6 dark:bg-slate-900">
      <div className="w-full max-w-md rounded-2xl border bg-white p-8 text-center shadow-sm dark:border-slate-700 dark:bg-slate-800">
        <div className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-xl bg-blue-100 dark:bg-blue-900/40">
          <Compass
            className="h-7 w-7 text-blue-600 dark:text-blue-400"
            aria-hidden="true"
          />
        </div>

        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">
          Page not found
        </h1>

        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          Nothing lives at{" "}
          <span className="font-mono break-all text-slate-700 dark:text-slate-300">
            {location.pathname}
          </span>
          . The link may be out of date, or the record may have been deleted.
        </p>

        <div className="mt-6 flex flex-col gap-2 sm:flex-row sm:justify-center">
          <button
            type="button"
            onClick={() => navigate(-1)}
            className="rounded-lg border px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-700"
          >
            Go back
          </button>

          <button
            type="button"
            onClick={() => navigate("/dashboard")}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-blue-700"
          >
            Go to Command Center
          </button>
        </div>
      </div>
    </div>
  );
}
