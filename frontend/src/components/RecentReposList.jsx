import React from "react";
import {
  Clock,
  ExternalLink,
  FolderGit2,
  Globe,
  Loader2,
  Lock,
} from "lucide-react";
import CopyButton from "./CopyButton";
import { formatTimestamp } from "../utils/validation";

export default function RecentReposList({ repositories, loading }) {
  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl shadow-black/20">
      <div className="mb-5 flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-800 text-indigo-400">
            <Clock className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-white">
              Recently Created Repositories
            </h3>
            <p className="text-xs text-slate-400">
              History of repositories provisioned through this connector.
            </p>
          </div>
        </div>
        <span className="rounded-full border border-slate-700 bg-slate-950 px-2.5 py-0.5 text-xs font-medium text-slate-300">
          {repositories.length}
        </span>
      </div>

      {loading ? (
        <div className="flex items-center justify-center gap-2 py-10 text-sm text-slate-400">
          <Loader2 className="h-4 w-4 animate-spin text-indigo-400" />
          <span>Loading repository history...</span>
        </div>
      ) : repositories.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-800 bg-slate-950/50 px-6 py-10 text-center">
          <FolderGit2 className="mx-auto h-8 w-8 text-slate-600" />
          <p className="mt-3 text-sm font-medium text-slate-300">
            No repositories created yet
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Fill out the form to create your first repository on GitHub.
          </p>
        </div>
      ) : (
        <ul className="space-y-3">
          {repositories.map((repo) => (
            <li
              key={`${repo.github_repo_id}-${repo.id || repo.created_at}`}
              className="rounded-xl border border-slate-800 bg-slate-950/80 p-4 transition hover:border-slate-700"
            >
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <a
                      href={repo.html_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="truncate font-mono text-sm font-semibold text-indigo-300 hover:text-indigo-200 hover:underline"
                    >
                      {repo.full_name}
                    </a>
                    <span
                      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${
                        repo.private
                          ? "border-amber-500/30 bg-amber-500/10 text-amber-300"
                          : "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                      }`}
                    >
                      {repo.private ? (
                        <>
                          <Lock className="h-2.5 w-2.5" /> Private
                        </>
                      ) : (
                        <>
                          <Globe className="h-2.5 w-2.5" /> Public
                        </>
                      )}
                    </span>
                  </div>

                  {repo.description && (
                    <p className="mt-1.5 text-xs text-slate-300">{repo.description}</p>
                  )}

                  <div className="mt-2.5 flex flex-wrap items-center gap-2 text-[11px] text-slate-400">
                    {repo.auto_init && (
                      <span className="rounded bg-slate-800/80 px-2 py-0.5 text-slate-300">
                        README
                      </span>
                    )}
                    {repo.gitignore_template && (
                      <span className="rounded bg-slate-800/80 px-2 py-0.5 text-slate-300">
                        .gitignore: {repo.gitignore_template === "Node" ? "Node.js" : repo.gitignore_template}
                      </span>
                    )}
                    {repo.license_template && (
                      <span className="rounded bg-slate-800/80 px-2 py-0.5 uppercase text-slate-300">
                        {repo.license_template}
                      </span>
                    )}
                    <span>{formatTimestamp(repo.created_at)}</span>
                  </div>
                </div>

                <div className="flex shrink-0 flex-wrap items-center gap-2">
                  <a
                    href={repo.html_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500/50 hover:text-white"
                  >
                    <ExternalLink className="h-3.5 w-3.5" />
                    <span>Open</span>
                  </a>
                  <CopyButton
                    value={repo.html_url}
                    label="Copy URL"
                    copiedLabel="Copied!"
                  />
                  <CopyButton
                    value={repo.clone_url}
                    label="Copy Clone URL"
                    copiedLabel="Cloned URL Copied!"
                  />
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
