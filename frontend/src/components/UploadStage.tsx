"use client";

import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  UploadCloud,
  Sparkles,
  FileText,
  ShieldCheck,
  CheckCircle2,
  Loader2,
  ClipboardPaste,
  Table2,
  Plus,
  Trash2,
  Languages,
} from "lucide-react";
import { BlurText } from "@/components/reactbits/BlurText";
import { SpotlightCard } from "@/components/reactbits/SpotlightCard";
import { LANGUAGE_OPTIONS, type LanguageCode } from "@/types/lablens";

interface UploadStageProps {
  loading: boolean;
  error: string | null;
  language: LanguageCode;
  onLanguageChange: (lang: LanguageCode) => void;
  onUploadFile: (file: File) => void;
  onAnalyzeText: (text: string) => void;
  onRunDemo: () => void;
}

interface ManualRow {
  name: string;
  value: string;
  unit: string;
  range: string;
}

const SAMPLE_PASTE = `Hemoglobin: 11.4 g/dL (12.0 - 15.5)
WBC: 6.8 10^3/uL (4.0 - 11.0)
Glucose: 112 mg/dL (70 - 99)
Creatinine: 0.88 mg/dL (0.60 - 1.20)
ALT: 34 U/L (7 - 55)`;

const INITIAL_MANUAL_ROWS: ManualRow[] = [
  { name: "Hemoglobin", value: "11.4", unit: "g/dL", range: "12.0 - 15.5" },
  { name: "Glucose", value: "112", unit: "mg/dL", range: "70 - 99" },
  { name: "WBC", value: "6.8", unit: "10^3/uL", range: "4.0 - 11.0" },
];

const ANALYSIS_STEPS = [
  "Extracting lab values securely",
  "Comparing against your report's reference ranges in code",
  "Generating calm summary & doctor questions via safety guardrail",
];

export function UploadStage({
  loading,
  error,
  language,
  onLanguageChange,
  onUploadFile,
  onAnalyzeText,
  onRunDemo,
}: UploadStageProps) {
  const [dragActive, setDragActive] = useState(false);
  const [mode, setMode] = useState<"upload" | "manual" | "paste">("upload");
  const [pastedText, setPastedText] = useState("");
  const [manualRows, setManualRows] = useState<ManualRow[]>(INITIAL_MANUAL_ROWS);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    if (file) onUploadFile(file);
  };

  const handleManualSubmit = () => {
    const lines = manualRows
      .filter((r) => r.name.trim() && r.value.trim())
      .map(
        (r) =>
          `${r.name.trim()} | ${r.value.trim()} | ${r.unit.trim() || ""} | ${
            r.range.trim() || ""
          }`
      );
    if (lines.length > 0) {
      onAnalyzeText(lines.join("\n"));
    }
  };

  const updateRow = (idx: number, field: keyof ManualRow, val: string) => {
    setManualRows((prev) =>
      prev.map((row, i) => (i === idx ? { ...row, [field]: val } : row))
    );
  };

  return (
    <div className="mx-auto max-w-4xl">
      {/* Hero Copy */}
      <motion.div
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
        className="text-center"
      >
        <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-sage-200/80 bg-white/80 px-3.5 py-1.5 text-xs font-medium text-sage-700 shadow-sm backdrop-blur">
          <ShieldCheck className="h-3.5 w-3.5 text-sage-600" />
          <span>Session-only · Auto-deletes in 24h · No diagnosis or tracking</span>
        </div>

        <h1 className="mx-auto max-w-2xl text-4xl font-semibold tracking-tight text-ink sm:text-5xl">
          <BlurText text="Understand your lab report," />{" "}
          <span className="font-serif italic font-normal text-sage-600">
            <BlurText text="calmly and clearly." delayOffset={0.24} />
          </span>
        </h1>

        <p className="mx-auto mt-4 max-w-xl text-base leading-relaxed text-muted sm:text-lg">
          Upload a PDF or photo, enter values manually, or paste lab lines.
          Every value is checked deterministically against reference ranges.
        </p>
      </motion.div>

      {/* Main Card */}
      <motion.div
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.08, ease: [0.22, 1, 0.36, 1] }}
        className="mt-9 rounded-3xl border border-black/[0.07] bg-white/85 p-5 shadow-soft backdrop-blur-md sm:p-7"
      >
        {/* Mode switcher + Language + Demo */}
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex flex-wrap rounded-full bg-sage-50 p-1">
            <button
              type="button"
              onClick={() => setMode("upload")}
              className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-medium transition ${
                mode === "upload"
                  ? "bg-white text-ink shadow-sm"
                  : "text-muted hover:text-ink"
              }`}
            >
              <UploadCloud className="h-3.5 w-3.5" />
              Upload PDF / Photo
            </button>
            <button
              type="button"
              onClick={() => setMode("manual")}
              className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-medium transition ${
                mode === "manual"
                  ? "bg-white text-ink shadow-sm"
                  : "text-muted hover:text-ink"
              }`}
            >
              <Table2 className="h-3.5 w-3.5" />
              Manual Entry
            </button>
            <button
              type="button"
              onClick={() => setMode("paste")}
              className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-medium transition ${
                mode === "paste"
                  ? "bg-white text-ink shadow-sm"
                  : "text-muted hover:text-ink"
              }`}
            >
              <ClipboardPaste className="h-3.5 w-3.5" />
              Paste Text
            </button>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <label className="inline-flex items-center gap-1.5 rounded-full border border-black/[0.08] bg-white px-3 py-1.5 text-xs text-muted shadow-sm">
              <Languages className="h-3.5 w-3.5 text-sage-600" />
              <select
                value={language}
                onChange={(e) => onLanguageChange(e.target.value as LanguageCode)}
                aria-label="Output language"
                className="bg-transparent text-xs font-medium text-ink focus:outline-none"
              >
                {LANGUAGE_OPTIONS.map((opt) => (
                  <option key={opt.code} value={opt.code}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </label>

            <button
              type="button"
              disabled={loading}
              onClick={onRunDemo}
              className="group inline-flex items-center gap-2 rounded-full border border-sage-200 bg-sage-50/90 px-4 py-1.5 text-xs font-semibold text-sage-700 transition hover:border-sage-500/40 hover:bg-sage-100 disabled:opacity-50"
            >
              <Sparkles className="h-3.5 w-3.5 text-sage-600 transition-transform group-hover:rotate-12" />
              Try Demo
            </button>
          </div>
        </div>

        <AnimatePresence mode="wait">
          {loading ? (
            <motion.div
              key="loading"
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0 }}
              className="flex flex-col items-center justify-center rounded-2xl border border-sage-200/70 bg-sage-50/50 px-6 py-14 text-center"
            >
              <div className="relative mb-5 flex h-14 w-14 items-center justify-center rounded-2xl bg-white shadow-sm">
                <Loader2 className="h-6 w-6 animate-spin text-sage-600" />
              </div>
              <p className="text-base font-semibold text-ink">
                Reviewing your report carefully...
              </p>
              <div className="mt-5 space-y-2.5 text-left">
                {ANALYSIS_STEPS.map((step, i) => (
                  <motion.div
                    key={step}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.35 }}
                    className="flex items-center gap-2.5 text-xs text-muted"
                  >
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-sage-600" />
                    <span>{step}</span>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          ) : mode === "upload" ? (
            <motion.div
              key="upload"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onDragOver={(e) => {
                e.preventDefault();
                setDragActive(true);
              }}
              onDragLeave={() => setDragActive(false)}
              onDrop={handleDrop}
              onClick={() => inputRef.current?.click()}
              className={`group relative cursor-pointer rounded-2xl border-2 border-dashed px-6 py-12 text-center transition-all ${
                dragActive
                  ? "border-sage-500 bg-sage-50/90 scale-[1.01]"
                  : "border-sage-200 bg-sage-50/35 hover:border-sage-500/60 hover:bg-sage-50/70"
              }`}
            >
              <input
                ref={inputRef}
                type="file"
                accept=".pdf,image/png,image/jpeg,image/webp,image/tiff"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) onUploadFile(f);
                }}
              />
              <motion.div
                animate={{ y: dragActive ? -4 : 0 }}
                className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-white text-sage-600 shadow-card transition-transform group-hover:scale-105"
              >
                <FileText className="h-6 w-6" />
              </motion.div>
              <p className="text-base font-semibold text-ink">
                Drop your lab report here, or click to browse
              </p>
              <p className="mt-1.5 text-xs text-muted">
                Supports PDF, PNG, JPG, WEBP up to 15 MB · Encrypted &amp; auto-purged after 24 hours
              </p>
            </motion.div>
          ) : mode === "manual" ? (
            <motion.div
              key="manual"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-3"
            >
              <div className="space-y-2">
                <div className="hidden grid-cols-12 gap-2 px-1 text-[11px] font-semibold uppercase tracking-wide text-muted sm:grid">
                  <span className="col-span-4">Test Name</span>
                  <span className="col-span-2">Result</span>
                  <span className="col-span-2">Unit</span>
                  <span className="col-span-3">Reference Range</span>
                  <span className="col-span-1" />
                </div>

                {manualRows.map((row, idx) => (
                  <div
                    key={idx}
                    className="grid grid-cols-1 gap-2 rounded-xl border border-black/[0.06] bg-sage-50/35 p-2.5 sm:grid-cols-12 sm:border-0 sm:bg-transparent sm:p-0"
                  >
                    <input
                      type="text"
                      placeholder="e.g. Hemoglobin"
                      value={row.name}
                      onChange={(e) => updateRow(idx, "name", e.target.value)}
                      className="rounded-xl border border-sage-200 bg-white px-3 py-2 text-xs text-ink focus:border-sage-500 focus:outline-none sm:col-span-4"
                    />
                    <input
                      type="text"
                      placeholder="11.4"
                      value={row.value}
                      onChange={(e) => updateRow(idx, "value", e.target.value)}
                      className="rounded-xl border border-sage-200 bg-white px-3 py-2 font-mono text-xs text-ink focus:border-sage-500 focus:outline-none sm:col-span-2"
                    />
                    <input
                      type="text"
                      placeholder="g/dL"
                      value={row.unit}
                      onChange={(e) => updateRow(idx, "unit", e.target.value)}
                      className="rounded-xl border border-sage-200 bg-white px-3 py-2 font-mono text-xs text-ink focus:border-sage-500 focus:outline-none sm:col-span-2"
                    />
                    <input
                      type="text"
                      placeholder="12.0 - 15.5"
                      value={row.range}
                      onChange={(e) => updateRow(idx, "range", e.target.value)}
                      className="rounded-xl border border-sage-200 bg-white px-3 py-2 font-mono text-xs text-ink focus:border-sage-500 focus:outline-none sm:col-span-3"
                    />
                    <button
                      type="button"
                      onClick={() =>
                        setManualRows((prev) =>
                          prev.length > 1 ? prev.filter((_, i) => i !== idx) : prev
                        )
                      }
                      aria-label="Remove row"
                      className="inline-flex items-center justify-center rounded-xl border border-black/[0.06] bg-white p-2 text-muted hover:text-rose-600 sm:col-span-1"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                <button
                  type="button"
                  onClick={() =>
                    setManualRows((prev) => [
                      ...prev,
                      { name: "", value: "", unit: "", range: "" },
                    ])
                  }
                  className="inline-flex items-center gap-1.5 rounded-full border border-sage-200 bg-white px-3.5 py-1.5 text-xs font-medium text-sage-700 hover:bg-sage-50"
                >
                  <Plus className="h-3.5 w-3.5" />
                  Add another test
                </button>

                <button
                  type="button"
                  disabled={!manualRows.some((r) => r.name.trim() && r.value.trim())}
                  onClick={handleManualSubmit}
                  className="rounded-full bg-sage-600 px-5 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-sage-700 disabled:opacity-40"
                >
                  Explain Entered Values
                </button>
              </div>
            </motion.div>
          ) : (
            <motion.div
              key="paste"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-3"
            >
              <textarea
                rows={6}
                value={pastedText}
                onChange={(e) => setPastedText(e.target.value)}
                placeholder="Paste lab lines, e.g. Hemoglobin: 11.4 g/dL (12.0 - 15.5)"
                className="w-full rounded-2xl border border-sage-200 bg-sage-50/30 p-4 font-mono text-xs text-ink placeholder:text-muted/60 focus:border-sage-500 focus:bg-white focus:outline-none"
              />
              <div className="flex flex-wrap items-center justify-between gap-2">
                <button
                  type="button"
                  onClick={() => setPastedText(SAMPLE_PASTE)}
                  className="text-xs font-medium text-sage-700 underline underline-offset-4 hover:text-sage-600"
                >
                  Insert sample text
                </button>
                <button
                  type="button"
                  disabled={pastedText.trim().length < 10}
                  onClick={() => onAnalyzeText(pastedText)}
                  className="rounded-full bg-sage-600 px-5 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-sage-700 disabled:opacity-40"
                >
                  Explain Pasted Results
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {error && (
          <motion.div
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-4 rounded-xl border border-amber-200 bg-amber-50/90 px-4 py-3 text-xs text-amber-900"
          >
            {error}
          </motion.div>
        )}
      </motion.div>

      {/* Calm 3-pillar trust strip */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.16 }}
        className="mt-8 grid gap-4 sm:grid-cols-3"
      >
        {[
          {
            title: "Deterministic Range Checks",
            desc: "High, low, and normal flags are computed strictly in code against your lab's numbers—never guessed by AI.",
          },
          {
            title: "Curated + Guarded Explanations",
            desc: "Descriptions come from our structured knowledge base, with an output safety filter blocking diagnosis or drug advice.",
          },
          {
            title: "Ephemeral by Default",
            desc: "No account required. Delete your report and parsed data in one click anytime, or let it auto-expire in 24 hours.",
          },
        ].map((item) => (
          <SpotlightCard
            key={item.title}
            className="rounded-2xl border border-black/[0.06] bg-white/75 p-4 backdrop-blur-sm transition-transform duration-300 hover:-translate-y-0.5"
          >
            <h3 className="text-sm font-semibold text-ink">{item.title}</h3>
            <p className="mt-1 text-xs leading-relaxed text-muted">{item.desc}</p>
          </SpotlightCard>
        ))}
      </motion.div>
    </div>
  );
}
