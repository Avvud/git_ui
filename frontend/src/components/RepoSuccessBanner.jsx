import React from "react";
import { CheckCircle2, ExternalLink, Lock, Globe, X } from "lucide-react";
import CopyButton from "./CopyButton";

export default function RepoSuccessBanner({ repository, onDismiss }) {
  if (!repository) return null;

  return (
    <section
      role="status"
      aria-live="polite"
      className="rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-6 shadow-lg shadow-emerald-950/20"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-300">
            <CheckCircle2 className="h-5 w-5" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-base font-semibold text-emerald-100">
                Repository created successfully
              </h3>
              <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/15 px-2.5 py-0.5 text-xs font-medium text-emerald-200">
                {repository.private ? (
                  <>
                    <Lock className="h-3 w-3" /> Private
                  </>
                ) : (
                  <>
                    <Globe className="h-3 w-3" /> Public
                  </>
                )}
              </span>
            </div>

            <p className="mt-1 font-mono text-sm font-medium text-white">
              {repository.full_name}
            </p>

            <div className="mt-3 space-y-1.5 text-xs text-slate-300">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-slate-400">Repository URL:</span>
                <a
                  href={repository.html_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="break-all font-mono text-emerald-300 hover:underline"
                >
                  {repository.html_url}
                </a>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-slate-400">Git Clone URL:</span>
                <code className="break-all rounded bg-slate-900/80 px-2 py-0.5 font-mono text-slate-200">
                  {repository.clone_url}
                </code>
              </div>
            </div>

            <div className="mt-4 flex flex-wrap items-center gap-2.5">
              <a
                href={repository.html_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white transition hover:bg-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-400"
              >
                <ExternalLink className="h-3.5 w-3.5" />
                <span>Open on GitHub</span>
              </a>

              <CopyButton
                value={repository.html_url}
                label="Copy Repository URL"
                copiedLabel="Repository URL Copied!"
              />

              <CopyButton
                value={repository.clone_url}
                label="Copy Clone URL"
                copiedLabel="Clone URL Copied!"
              />
            </div>
          </div>
        </div>

        {onDismiss && (
          <button
            type="button"
            onClick={onDismiss}
            aria-label="Dismiss notification"
            className="rounded-lg p-1 text-emerald-300/70 transition hover:bg-emerald-500/20 hover:text-emerald-100"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>
    </section>
  );
}
