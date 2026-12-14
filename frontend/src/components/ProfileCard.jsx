import React from "react";
import { CheckCircle2, ExternalLink, FolderGit2, Plus } from "lucide-react";

export default function ProfileCard({ user, onCreateNewClick }) {
  const repoCount =
    user.total_repos !== null && user.total_repos !== undefined
      ? user.total_repos
      : user.public_repos;

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl shadow-black/20">
      <div className="flex flex-col justify-between gap-6 md:flex-row md:items-center">
        <div className="flex items-center gap-4">
          <div className="relative shrink-0">
            <img
              src={user.avatar_url || "https://github.com/ghost.png"}
              alt={`${user.username} GitHub avatar`}
              className="h-16 w-16 rounded-2xl border border-slate-700 object-cover shadow-md sm:h-20 sm:w-20"
            />
            <span
              title="Connected"
              className="absolute -bottom-1 -right-1 flex h-5 w-5 items-center justify-center rounded-full border-2 border-slate-900 bg-emerald-500"
            >
              <CheckCircle2 className="h-3 w-3 text-slate-950" />
            </span>
          </div>

          <div>
            <div className="flex flex-wrap items-center gap-2.5">
              <h2 className="text-xl font-bold text-white">
                {user.name || user.username}
              </h2>
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                Connected
              </span>
            </div>

            <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-slate-400">
              <a
                href={user.profile_url || `https://github.com/${user.username}`}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 font-mono text-indigo-300 hover:text-indigo-200 hover:underline"
              >
                <span>@{user.username}</span>
                <ExternalLink className="h-3.5 w-3.5" />
              </a>

              {repoCount !== null && repoCount !== undefined && (
                <span className="inline-flex items-center gap-1.5 text-slate-300">
                  <FolderGit2 className="h-4 w-4 text-slate-400" />
                  <span>
                    <strong className="font-semibold text-white">{repoCount}</strong>{" "}
                    {repoCount === 1 ? "repository" : "repositories"}
                    {user.total_private_repos !== null &&
                      user.total_private_repos !== undefined && (
                        <span className="text-slate-400">
                          {" "}
                          ({user.public_repos ?? 0} public, {user.total_private_repos} private)
                        </span>
                      )}
                  </span>
                </span>
              )}
            </div>
          </div>
        </div>

        <button
          type="button"
          onClick={onCreateNewClick}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/25 transition hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-900"
        >
          <Plus className="h-4 w-4" />
          <span>Create New Repository</span>
        </button>
      </div>
    </section>
  );
}
