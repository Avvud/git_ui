import React, { useRef, useState } from "react";
import {
  AlertCircle,
  BookOpen,
  FileCode2,
  FolderPlus,
  Globe,
  Loader2,
  Lock,
  Scale,
} from "lucide-react";
import { validateRepoName } from "../utils/validation";

const DEFAULT_GITIGNORE_OPTIONS = [
  { value: "", label: "None" },
  { value: "Python", label: "Python" },
  { value: "Node", label: "Node.js" },
  { value: "Java", label: "Java" },
  { value: "C++", label: "C++" },
  { value: "Go", label: "Go" },
  { value: "Rust", label: "Rust" },
  { value: "Ruby", label: "Ruby" },
  { value: "VisualStudio", label: "Visual Studio" },
];

const DEFAULT_LICENSE_OPTIONS = [
  { value: "", label: "None" },
  { value: "mit", label: "MIT" },
  { value: "apache-2.0", label: "Apache 2.0" },
  { value: "gpl-3.0", label: "GPL 3.0" },
];

export default function CreateRepoForm({
  username,
  templates,
  onSubmit,
  nameInputRef,
}) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [visibility, setVisibility] = useState("public");
  const [autoInit, setAutoInit] = useState(true);
  const [gitignoreTemplate, setGitignoreTemplate] = useState("");
  const [licenseTemplate, setLicenseTemplate] = useState("");

  const [touchedName, setTouchedName] = useState(false);
  const [formError, setFormError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Synchronous ref lock prevents rapid double-clicks before React re-renders.
  const submitLockRef = useRef(false);

  const nameValidationError = touchedName ? validateRepoName(name) : null;

  const gitignoreOptions = templates?.gitignore?.length
    ? [{ value: "", label: "None" }, ...templates.gitignore]
    : DEFAULT_GITIGNORE_OPTIONS;

  const licenseOptions = templates?.licenses?.length
    ? [{ value: "", label: "None" }, ...templates.licenses]
    : DEFAULT_LICENSE_OPTIONS;

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitLockRef.current || isSubmitting) {
      return;
    }

    setTouchedName(true);
    const validationErr = validateRepoName(name);
    if (validationErr) {
      setFormError(validationErr);
      return;
    }

    submitLockRef.current = true;
    setIsSubmitting(true);
    setFormError("");

    try {
      await onSubmit({
        name: name.trim(),
        description: description.trim(),
        visibility,
        auto_init: autoInit,
        gitignore_template: gitignoreTemplate || null,
        license_template: licenseTemplate || null,
      });

      // Reset form after successful creation
      setName("");
      setDescription("");
      setVisibility("public");
      setAutoInit(true);
      setGitignoreTemplate("");
      setLicenseTemplate("");
      setTouchedName(false);
    } catch (err) {
      setFormError(err?.message || "Unable to create repository. Please try again.");
    } finally {
      submitLockRef.current = false;
      setIsSubmitting(false);
    }
  }

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl shadow-black/20">
      <div className="mb-6 flex items-center gap-3 border-b border-slate-800 pb-4">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/15 text-indigo-400">
          <FolderPlus className="h-5 w-5" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-white">Create a New Repository</h3>
          <p className="text-xs text-slate-400">
            Configure repository settings and provision it directly on GitHub.
          </p>
        </div>
      </div>

      {formError && (
        <div
          role="alert"
          className="mb-5 flex items-start gap-2.5 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3.5 text-sm text-rose-200"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
          <span>{formError}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} noValidate className="space-y-5">
        {/* Repository Name */}
        <div>
          <label
            htmlFor="repo-name"
            className="block text-sm font-medium text-slate-200"
          >
            Repository Name <span className="text-rose-400">*</span>
          </label>
          <div className="mt-1.5 flex items-center overflow-hidden rounded-xl border border-slate-700 bg-slate-950 focus-within:border-indigo-500 focus-within:ring-2 focus-within:ring-indigo-500/30">
            <span className="hidden border-r border-slate-800 bg-slate-900/80 px-3.5 py-2.5 font-mono text-xs text-slate-400 sm:inline-block">
              {username}/
            </span>
            <input
              ref={nameInputRef}
              id="repo-name"
              name="name"
              type="text"
              required
              maxLength={100}
              autoComplete="off"
              placeholder="my-awesome-project"
              value={name}
              disabled={isSubmitting}
              onChange={(e) => {
                setName(e.target.value);
                if (formError) setFormError("");
              }}
              onBlur={() => setTouchedName(true)}
              className="w-full bg-transparent px-3.5 py-2.5 font-mono text-sm text-white placeholder-slate-500 focus:outline-none disabled:opacity-60"
            />
          </div>
          {nameValidationError ? (
            <p className="mt-1.5 text-xs text-rose-400">{nameValidationError}</p>
          ) : (
            <p className="mt-1.5 text-xs text-slate-400">
              Letters, numbers, hyphens (<code className="font-mono">-</code>), underscores (<code className="font-mono">_</code>), and periods (<code className="font-mono">.</code>) up to 100 chars.
            </p>
          )}
        </div>

        {/* Description */}
        <div>
          <div className="flex items-center justify-between">
            <label
              htmlFor="repo-description"
              className="block text-sm font-medium text-slate-200"
            >
              Description <span className="text-xs font-normal text-slate-400">(optional)</span>
            </label>
            <span className="text-xs text-slate-500">{description.length}/350</span>
          </div>
          <textarea
            id="repo-description"
            name="description"
            rows={2}
            maxLength={350}
            placeholder="Short summary of what this repository is for..."
            value={description}
            disabled={isSubmitting}
            onChange={(e) => setDescription(e.target.value)}
            className="mt-1.5 w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-60"
          />
        </div>

        {/* Visibility */}
        <div>
          <span className="block text-sm font-medium text-slate-200">Visibility</span>
          <div className="mt-2 grid gap-3 sm:grid-cols-2">
            <label
              className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3.5 transition ${
                visibility === "public"
                  ? "border-indigo-500 bg-indigo-500/10"
                  : "border-slate-800 bg-slate-950/70 hover:border-slate-700"
              }`}
            >
              <input
                type="radio"
                name="visibility"
                value="public"
                checked={visibility === "public"}
                disabled={isSubmitting}
                onChange={() => setVisibility("public")}
                className="mt-1 h-4 w-4 text-indigo-600 focus:ring-indigo-500"
              />
              <div>
                <div className="flex items-center gap-1.5 text-sm font-medium text-white">
                  <Globe className="h-4 w-4 text-emerald-400" />
                  <span>Public</span>
                </div>
                <p className="mt-0.5 text-xs text-slate-400">
                  Anyone on the internet can see this repository.
                </p>
              </div>
            </label>

            <label
              className={`flex cursor-pointer items-start gap-3 rounded-xl border p-3.5 transition ${
                visibility === "private"
                  ? "border-indigo-500 bg-indigo-500/10"
                  : "border-slate-800 bg-slate-950/70 hover:border-slate-700"
              }`}
            >
              <input
                type="radio"
                name="visibility"
                value="private"
                checked={visibility === "private"}
                disabled={isSubmitting}
                onChange={() => setVisibility("private")}
                className="mt-1 h-4 w-4 text-indigo-600 focus:ring-indigo-500"
              />
              <div>
                <div className="flex items-center gap-1.5 text-sm font-medium text-white">
                  <Lock className="h-4 w-4 text-amber-400" />
                  <span>Private</span>
                </div>
                <p className="mt-0.5 text-xs text-slate-400">
                  You choose who can see and commit to this repository.
                </p>
              </div>
            </label>
          </div>
        </div>

        {/* Initialize with README */}
        <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
          <label className="flex cursor-pointer items-start gap-3">
            <input
              id="auto-init"
              type="checkbox"
              checked={autoInit}
              disabled={isSubmitting}
              onChange={(e) => setAutoInit(e.target.checked)}
              className="mt-0.5 h-4 w-4 rounded border-slate-600 bg-slate-900 text-indigo-600 focus:ring-indigo-500"
            />
            <div>
              <div className="flex items-center gap-1.5 text-sm font-medium text-white">
                <BookOpen className="h-4 w-4 text-indigo-400" />
                <span>Initialize with README</span>
              </div>
              <p className="mt-0.5 text-xs text-slate-400">
                Automatically creates an initial Git commit with a <code className="font-mono text-slate-300">README.md</code> file so you can clone immediately.
              </p>
            </div>
          </label>
        </div>

        {/* .gitignore & License */}
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label
              htmlFor="gitignore-select"
              className="flex items-center gap-1.5 text-sm font-medium text-slate-200"
            >
              <FileCode2 className="h-4 w-4 text-slate-400" />
              <span>Add .gitignore</span>
            </label>
            <select
              id="gitignore-select"
              value={gitignoreTemplate}
              disabled={isSubmitting}
              onChange={(e) => setGitignoreTemplate(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-60"
            >
              {gitignoreOptions.map((opt) => (
                <option key={opt.value || "none"} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="license-select"
              className="flex items-center gap-1.5 text-sm font-medium text-slate-200"
            >
              <Scale className="h-4 w-4 text-slate-400" />
              <span>License</span>
            </label>
            <select
              id="license-select"
              value={licenseTemplate}
              disabled={isSubmitting}
              onChange={(e) => setLicenseTemplate(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-60"
            >
              {licenseOptions.map((opt) => (
                <option key={opt.value || "none"} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex items-center justify-end border-t border-slate-800 pt-5">
          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/25 transition hover:bg-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-400 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:cursor-not-allowed disabled:opacity-70 sm:w-auto"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Creating Repository...</span>
              </>
            ) : (
              <>
                <FolderPlus className="h-4 w-4" />
                <span>Create Repository</span>
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}
