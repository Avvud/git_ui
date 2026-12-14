import React from "react";
import { GitBranch, LogOut, ShieldCheck } from "lucide-react";

export default function Navbar({ user, onDisconnect, disconnecting }) {
  const isConnected = Boolean(user?.connected);

  return (
    <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-slate-950/85 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 shadow-lg shadow-indigo-500/20">
            <GitBranch className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-base font-semibold tracking-tight text-white sm:text-lg">
              RepoForge
            </h1>
            <p className="text-xs text-slate-400">
              Automated GitHub Repository Connector
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span
            className={`hidden items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium sm:inline-flex ${
              isConnected
                ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                : "border-slate-700 bg-slate-900 text-slate-400"
            }`}
          >
            <span
              className={`h-2 w-2 rounded-full ${
                isConnected ? "animate-pulse bg-emerald-400" : "bg-slate-500"
              }`}
            />
            {isConnected ? "Connected to GitHub" : "Not Connected"}
          </span>

          {isConnected && (
            <div className="flex items-center gap-2.5">
              <div className="hidden items-center gap-2 rounded-full border border-slate-800 bg-slate-900/90 py-1 pl-1.5 pr-3 md:flex">
                {user.avatar_url ? (
                  <img
                    src={user.avatar_url}
                    alt={`${user.username} avatar`}
                    className="h-6 w-6 rounded-full object-cover"
                  />
                ) : (
                  <ShieldCheck className="h-5 w-5 text-indigo-400" />
                )}
                <span className="text-xs font-medium text-slate-200">
                  @{user.username}
                </span>
              </div>

              <button
                type="button"
                onClick={onDisconnect}
                disabled={disconnecting}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700/80 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-rose-500/40 hover:bg-rose-500/10 hover:text-rose-300 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span>{disconnecting ? "Disconnecting..." : "Disconnect"}</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
