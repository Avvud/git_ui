const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: {
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...(options.headers || {}),
    },
    ...options,
  });

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json();
  }

  if (!response.ok) {
    let message = `Request failed (HTTP ${response.status})`;
    if (data) {
      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail) && data.detail.length > 0) {
        message = data.detail[0]?.msg || message;
      } else if (typeof data.message === "string") {
        message = data.message;
      }
    }
    throw new ApiError(message, response.status);
  }

  return data;
}

export function getGitHubLoginUrl() {
  return `${API_BASE}/api/auth/login`;
}

export function fetchCurrentUser(refresh = true) {
  return request(`/api/auth/me?refresh=${refresh ? "true" : "false"}`);
}

export function logoutGitHub() {
  return request("/api/auth/logout", { method: "POST" });
}

export function fetchRepoTemplates() {
  return request("/api/repos/templates");
}

export function fetchRecentRepositories() {
  return request("/api/repos");
}

export function createRepository(payload) {
  return request("/api/repos", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
