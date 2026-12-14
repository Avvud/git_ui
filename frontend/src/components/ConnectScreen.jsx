import React from "react";
import {
  AlertCircle,
  ArrowRight,
  FolderGit2,
  Github,
  KeyRound,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { getGitHubLoginUrl } from "../api/client";

export default function ConnectScreen({ authError, oauthConfigured = true }) {
  function handleConnect() {
    window.location.href = getGitHubLoginUrl();
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 sm:py-16">
      {authError && (
        <div
          role="alert"
          className="mb-8 flex items-start gap-3 rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200"
        >
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-400" />
          <div>
            <p className="font-medium text-rose-100">Authentication Error</p>
            <p className="mt-0.5 text-rose-200/90">{authError}</p>
          </div>
        </div>
      )}

      {!oauthConfigured && !authError && (
        <div
          role="alert"
          className="mb-8 flex items-start gap-3 rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-200"
        >
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
          <div>
            <p className="font-medium text-amber-100">OAuth Setup Required</p>
            <p className="mt-0.5 text-amber-200/90">
              Configure <code className="rounded bg-amber-950/60 px-1.5 py-0.5 font-mono text-xs">GITHUB_CLIENT_ID</code> and{" "}
              <code className="rounded bg-amber-950/60 px-1.5 py-0.5 font-mono text-xs">GITHUB_CLIENT_SECRET</code> in your backend{" "}
              <code className="rounded bg-amber-950/60 px-1.5 py-0.5 font-mono text-xs">.env</code> file to enable GitHub login.
            </p>
          </div>
        </div>
      )}

      <div className="overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-b from-slate-900 to-slate-950 shadow-2xl shadow-black/40">
        <div className="p-8 sm:p-12">
          <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-1 text-xs font-medium text-indigo-300">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Direct GitHub REST API Integration</span>
          </div>

          <h2 className="mt-5 text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Create GitHub repositories in seconds, without leaving your workflow.
          </h2>

          <p className="mt-4 max-w-2xl text-base leading-relaxed text-slate-300">
            Connect your GitHub account securely via OAuth 2.0 to provision new public or
            private repositories with README initialization, <code className="font-mono text-indigo-300">.gitignore</code> templates,
            and open-source licenses automatically.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-4">
            <button
              type="button"
              onClick={handleConnect}
              className="inline-flex items-center gap-2.5 rounded-xl bg-white px-6 py-3.5 text-sm font-semibold text-slate-950 shadow-lg shadow-white/10 transition hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 focus:ring-offset-slate-950"
            >
              <Github className="h-5 w-5" />
              <span>Connect GitHub</span>
              <ArrowRight className="h-4 w-4" />
            </button>
            <span className="text-xs text-slate-400">
              Uses official GitHub OAuth 2.0 • Tokens stay encrypted on the server
            </span>
          </div>
        </div>

        <div className="grid gap-px border-t border-slate-800 bg-slate-800 sm:grid-cols-3">
          <div className="bg-slate-950/90 p-6">
            <ShieldCheck className="h-5 w-5 text-emerald-400" />
            <h3 className="mt-3 text-sm font-semibold text-white">Server-Side Token Security</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Access tokens are encrypted at rest and never exposed to browser JavaScript or local storage.
            </p>
          </div>
          <div className="bg-slate-950/90 p-6">
            <FolderGit2 className="h-5 w-5 text-indigo-400" />
            <h3 className="mt-3 text-sm font-semibold text-white">Instant Git Initialization</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Initialize repositories with a README, language-specific <code className="font-mono">.gitignore</code>, and license in one click.
            </p>
          </div>
          <div className="bg-slate-950/90 p-6">
            <KeyRound className="h-5 w-5 text-violet-400" />
            <h3 className="mt-3 text-sm font-semibold text-white">One-Click Clone & History</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Copy HTTPS clone URLs immediately and track every repository created through the connector.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
