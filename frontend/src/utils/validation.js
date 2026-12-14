const REPO_NAME_REGEX = /^[A-Za-z0-9._-]{1,100}$/;

/**
 * Validate a GitHub repository name before sending to the backend.
 * Returns null if valid, or a user-friendly error message string.
 */
export function validateRepoName(rawName) {
  const name = rawName.trim();
  if (!name) {
    return "Repository name is required.";
  }
  if (name.length > 100) {
    return "Repository name must be 100 characters or fewer.";
  }
  if (name === "." || name === "..") {
    return "Repository name cannot be '.' or '..'.";
  }
  if (name.startsWith(".") || name.endsWith(".")) {
    return "Repository name cannot start or end with a period.";
  }
  if (name.toLowerCase().endsWith(".git")) {
    return "Repository name cannot end with '.git'.";
  }
  if (!REPO_NAME_REGEX.test(name)) {
    return "Use only letters, numbers, hyphens (-), underscores (_), and periods (.).";
  }
  return null;
}

/**
 * Format an ISO timestamp into a readable local date/time string.
 */
export function formatTimestamp(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}
