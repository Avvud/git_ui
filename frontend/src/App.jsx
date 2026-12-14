import React, { useCallback, useEffect, useRef, useState } from "react";
import { AlertCircle, Loader2 } from "lucide-react";
import {
  createRepository,
  fetchCurrentUser,
  fetchRecentRepositories,
  fetchRepoTemplates,
  logoutGitHub,
} from "./api/client";
import ConnectScreen from "./components/ConnectScreen";
import CreateRepoForm from "./components/CreateRepoForm";
import Navbar from "./components/Navbar";
import ProfileCard from "./components/ProfileCard";
import RecentReposList from "./components/RecentReposList";
import RepoSuccessBanner from "./components/RepoSuccessBanner";

export default function App() {
  const [user, setUser] = useState(null);
  const [loadingAuth, setLoadingAuth] = useState(true);
  const [authError, setAuthError] = useState("");
  const [disconnecting, setDisconnecting] = useState(false);

  const [templates, setTemplates] = useState(null);
  const [recentRepos, setRecentRepos] = useState([]);
  const [loadingRepos, setLoadingRepos] = useState(false);
  const [reposError, setReposError] = useState("");
  const [createdRepo, setCreatedRepo] = useState(null);

  const formSectionRef = useRef(null);
  const nameInputRef = useRef(null);

  const loadDashboardData = useCallback(async () => {
    setLoadingRepos(true);
    setReposError("");
    try {
      const [reposData, templatesData] = await Promise.all([
        fetchRecentRepositories(),
        fetchRepoTemplates(),
      ]);
      setRecentRepos(reposData);
      setTemplates(templatesData);
    } catch (err) {
      if (err?.status === 401) {
        setUser({ connected: false, oauth_configured: true });
        setAuthError("Your GitHub session expired. Please reconnect your account.");
      } else {
        setReposError(err?.message || "Failed to load repository data.");
      }
    } finally {
      setLoadingRepos(false);
    }
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const urlError = params.get("auth_error");
    if (urlError) {
      setAuthError(urlError);
      params.delete("auth_error");
      const nextUrl =
        window.location.pathname +
        (params.toString() ? `?${params.toString()}` : "");
      window.history.replaceState({}, "", nextUrl);
    }

    let cancelled = false;
    async function init() {
      try {
        const profile = await fetchCurrentUser(true);
        if (cancelled) return;
        setUser(profile);
        if (profile.connected) {
          await loadDashboardData();
        }
      } catch (err) {
        if (!cancelled) {
          setUser({ connected: false, oauth_configured: true });
          setAuthError(
            err?.message || "Unable to connect to the backend service."
          );
        }
      } finally {
        if (!cancelled) {
          setLoadingAuth(false);
        }
      }
    }

    init();
    return () => {
      cancelled = true;
    };
  }, [loadDashboardData]);

  async function handleDisconnect() {
    setDisconnecting(true);
    try {
      await logoutGitHub();
      setUser({ connected: false, oauth_configured: user?.oauth_configured ?? true });
      setRecentRepos([]);
      setCreatedRepo(null);
      setAuthError("");
    } catch (err) {
      setReposError(err?.message || "Failed to disconnect GitHub account.");
    } finally {
      setDisconnecting(false);
    }
  }

  function handleCreateNewClick() {
    formSectionRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    setTimeout(() => {
      nameInputRef.current?.focus();
    }, 200);
  }

  async function handleCreateRepo(payload) {
    try {
      const result = await createRepository(payload);
      const repo = result.repository;
      setCreatedRepo(repo);
      setRecentRepos((prev) => [repo, ...prev]);
      // Refresh user profile counts quietly
      fetchCurrentUser(true)
        .then((updated) => setUser(updated))
        .catch(() => {});
      return result;
    } catch (err) {
      if (err?.status === 401) {
        setUser({ connected: false, oauth_configured: true });
        setAuthError("Your GitHub session expired. Please reconnect your account.");
      }
      throw err;
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <Navbar
        user={user}
        onDisconnect={handleDisconnect}
        disconnecting={disconnecting}
      />

      <main>
        {loadingAuth ? (
          <div className="flex min-h-[60vh] flex-col items-center justify-center gap-3 text-slate-400">
            <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
            <p className="text-sm">Checking GitHub connection...</p>
          </div>
        ) : !user?.connected ? (
          <ConnectScreen
            authError={authError}
            oauthConfigured={user?.oauth_configured ?? true}
          />
        ) : (
          <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
            <ProfileCard
              user={user}
              onCreateNewClick={handleCreateNewClick}
            />

            {reposError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
                <span>{reposError}</span>
              </div>
            )}

            {createdRepo && (
              <RepoSuccessBanner
                repository={createdRepo}
                onDismiss={() => setCreatedRepo(null)}
              />
            )}

            <div className="grid gap-6 lg:grid-cols-12">
              <div ref={formSectionRef} className="lg:col-span-6">
                <CreateRepoForm
                  username={user.username}
                  templates={templates}
                  onSubmit={handleCreateRepo}
                  nameInputRef={nameInputRef}
                />
              </div>

              <div className="lg:col-span-6">
                <RecentReposList
                  repositories={recentRepos}
                  loading={loadingRepos}
                />
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
