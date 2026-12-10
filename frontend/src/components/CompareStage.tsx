"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  GitCompareArrows,
  Sparkles,
  UploadCloud,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Minus,
  Download,
  RotateCcw,
  Loader2,
} from "lucide-react";
import { compareReports } from "@/lib/api";
import { UI_STRINGS } from "@/lib/i18n";
import type { ComparisonResponse, FlagStatus, LanguageCode } from "@/types/lablens";
import { SpotlightCard } from "@/components/reactbits/SpotlightCard";

const FLAG_BADGE: Record<FlagStatus, string> = {
  within: "bg-[#E6F4EE] text-[#137352]",
  above: "bg-[#FDF1E6] text-[#A6531B]",
  below: "bg-[#EAF0FB] text-[#2F5597]",
  unknown: "bg-[#EFF2F0] text-[#52605B]",
  verify: "bg-amber-50 text-amber-900",
};

export function CompareStage({ language }: { language: LanguageCode }) {
  const t = UI_STRINGS[language] || UI_STRINGS.en;
  const [olderLabel, setOlderLabel] = useState("");
  const [newerLabel, setNewerLabel] = useState("");
  const [fileA, setFileA] = useState<File | null>(null);
  const [fileB, setFileB] = useState<File | null>(null);
  const [textA, setTextA] = useState("");
  const [textB, setTextB] = useState("");
  const [lastWasDemo, setLastWasDemo] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ComparisonResponse | null>(null);

  const flagText = (f: FlagStatus) =>
    f === "within"
      ? t.flagWithin
      : f === "above"
      ? t.flagAbove
      : f === "below"
      ? t.flagBelow
      : f === "verify"
      ? t.flagVerify
      : t.flagUnknown;

  const runCompare = async (useDemo = false, langOverride?: LanguageCode) => {
    setLoading(true);
    setError(null);
    setLastWasDemo(useDemo);
    try {
      const data = await compareReports({
        fileA,
        fileB,
        textA,
        textB,
        olderLabel: useDemo ? olderLabel || "3 Months Ago" : olderLabel,
        newerLabel: useDemo ? newerLabel || "Today" : newerLabel,
        language: langOverride || language,
        useDemo,
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not compare reports.");
    } finally {
      setLoading(false);
    }
  };

  // Re-translate comparison result automatically if user switches language while viewing it
  useEffect(() => {
    if (result && result.language !== language && !loading) {
      void runCompare(lastWasDemo, language);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [language]);

  const handleExportComparison = () => {
    if (!result) return;
    const lines = [
      `LABLENS — ${t.compareOverviewTitle.toUpperCase()} (${result.older_label} vs ${result.newer_label})`,
      "=================================================================",
      "",
      result.summary,
      "",
      ...result.matched.map((m) => {
        const sign = m.delta > 0 ? "+" : "";
        return `- ${m.display_name} (${m.unit || ""}): ${m.older_value_text} (${flagText(
          m.older_flag
        )}) -> ${m.newer_value_text} (${flagText(m.newer_flag)}) | ${sign}${m.delta}`;
      }),
      "",
      t.compareQuestionsTitle.toUpperCase(),
      ...result.questions_for_doctor.map((q, i) => `${i + 1}. ${q}`),
      "",
      t.compareDisclaimer,
    ];
    const blob = new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "lablens-comparison.txt";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  if (result) {
    return (
      <div className="mx-auto max-w-5xl space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted">
            <span className="rounded-full border border-black/[0.06] bg-white px-3 py-1 font-medium text-ink shadow-sm">
              {result.older_label} → {result.newer_label}
            </span>
            <span className="rounded-full bg-sage-50 px-3 py-1 font-mono text-[11px] text-sage-700">
              {result.matched.length} {t.matchedLabel}
            </span>
            {loading && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-sage-50 px-3 py-1 text-xs font-medium text-sage-700">
                <Loader2 className="h-3 w-3 animate-spin" />
                {t.translatingBanner}
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleExportComparison}
              className="inline-flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3.5 py-1.5 text-xs font-medium text-ink hover:bg-sage-50"
            >
              <Download className="h-3.5 w-3.5 text-sage-600" />
              {t.exportTxt}
            </button>
            <button
              type="button"
              onClick={() => setResult(null)}
              className="inline-flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3.5 py-1.5 text-xs font-medium text-ink hover:bg-sage-50"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              {t.compareAnother}
            </button>
          </div>
        </div>

        <div className="rounded-3xl border border-black/[0.07] bg-white/90 p-6 shadow-soft">
          <h2 className="text-lg font-semibold text-ink">
            {t.compareOverviewTitle}
          </h2>
          <p className="mt-2.5 text-sm leading-relaxed text-ink/90">
            {result.summary}
          </p>
          {result.skipped_unit_mismatch.length > 0 && (
            <p className="mt-3 rounded-xl bg-amber-50 px-3.5 py-2 text-xs text-amber-900">
              {t.skippedUnitMismatch} {result.skipped_unit_mismatch.join(", ")}
            </p>
          )}
          <p className="mt-3 rounded-xl bg-sage-50/70 px-3.5 py-2 text-xs text-muted">
            {t.compareDisclaimer}
          </p>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          {result.matched.map((m, idx) => {
            const sign = m.delta > 0 ? "+" : "";
            return (
              <motion.div
                key={`${m.display_name}-${idx}`}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.04 }}
              >
                <SpotlightCard className="rounded-2xl border border-black/[0.07] bg-white/90 p-5 shadow-card">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="text-[11px] uppercase tracking-wider text-muted/80">
                        {m.panel}
                      </span>
                      <h3 className="text-base font-semibold text-ink">
                        {m.display_name}
                      </h3>
                    </div>

                    <span className="inline-flex items-center gap-1 rounded-full bg-sage-50 px-2.5 py-1 font-mono text-xs font-semibold text-sage-700">
                      {m.trend === "increased" && (
                        <TrendingUp className="h-3.5 w-3.5" />
                      )}
                      {m.trend === "decreased" && (
                        <TrendingDown className="h-3.5 w-3.5" />
                      )}
                      {m.trend === "unchanged" && (
                        <Minus className="h-3.5 w-3.5" />
                      )}
                      {sign}
                      {m.delta} {m.unit || ""}
                    </span>
                  </div>

                  <div className="mt-4 flex items-center justify-between gap-3 rounded-xl bg-canvas/80 px-3.5 py-3">
                    <div>
                      <div className="text-[10px] text-muted">
                        {result.older_label}
                      </div>
                      <div className="font-mono text-base font-semibold text-ink">
                        {m.older_value_text}{" "}
                        <span className="text-xs font-normal text-muted">
                          {m.unit}
                        </span>
                      </div>
                      <span
                        className={`mt-1 inline-block rounded-full px-2 py-0.5 text-[10px] font-semibold ${FLAG_BADGE[m.older_flag]}`}
                      >
                        {flagText(m.older_flag)}
                      </span>
                    </div>

                    <ArrowRight className="h-4 w-4 shrink-0 text-muted/60" />

                    <div className="text-right">
                      <div className="text-[10px] text-muted">
                        {result.newer_label}
                      </div>
                      <div className="font-mono text-base font-semibold text-ink">
                        {m.newer_value_text}{" "}
                        <span className="text-xs font-normal text-muted">
                          {m.unit}
                        </span>
                      </div>
                      <span
                        className={`mt-1 inline-block rounded-full px-2 py-0.5 text-[10px] font-semibold ${FLAG_BADGE[m.newer_flag]}`}
                      >
                        {flagText(m.newer_flag)}
                      </span>
                    </div>
                  </div>
                </SpotlightCard>
              </motion.div>
            );
          })}
        </div>

        <div className="rounded-3xl border border-sage-200/80 bg-white/90 p-6 shadow-card">
          <h3 className="text-base font-semibold text-ink">
            {t.compareQuestionsTitle}
          </h3>
          <ul className="mt-3 grid gap-2.5 sm:grid-cols-2">
            {result.questions_for_doctor.map((q, i) => (
              <li
                key={i}
                className="rounded-2xl border border-black/[0.05] bg-sage-50/40 p-3.5 text-xs leading-relaxed text-ink/90"
              >
                {i + 1}. {q}
              </li>
            ))}
          </ul>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
          {t.compareTitleStart}{" "}
          <span className="font-serif italic font-normal text-sage-600">
            {t.compareTitleAccent}
          </span>
        </h1>
        <p className="mx-auto mt-3 max-w-xl text-sm text-muted sm:text-base">
          {t.compareSubtitle}
        </p>
      </div>

      <div className="rounded-3xl border border-black/[0.07] bg-white/88 p-6 shadow-soft backdrop-blur-md">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-ink">
            <GitCompareArrows className="h-4 w-4 text-sage-600" />
            <span>{t.compareInputsTitle}</span>
          </div>

          <button
            type="button"
            disabled={loading}
            onClick={() => runCompare(true)}
            className="inline-flex items-center gap-2 rounded-full border border-sage-200 bg-sage-50 px-4 py-1.5 text-xs font-semibold text-sage-700 hover:bg-sage-100"
          >
            <Sparkles className="h-3.5 w-3.5 text-sage-600" />
            {t.trySampleCompare}
          </button>
        </div>

        <div className="grid gap-5 md:grid-cols-2">
          {/* Earlier Report */}
          <div className="space-y-3 rounded-2xl border border-black/[0.06] bg-canvas/60 p-4">
            <input
              type="text"
              value={olderLabel}
              onChange={(e) => setOlderLabel(e.target.value)}
              placeholder={t.earlierLabelPlaceholder}
              className="w-full rounded-xl border border-sage-200 bg-white px-3 py-2 text-xs font-semibold text-ink focus:border-sage-500 focus:outline-none"
            />
            <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-dashed border-sage-200 bg-white px-3 py-3 text-xs text-muted hover:border-sage-500">
              <UploadCloud className="h-4 w-4 text-sage-600" />
              <span>{fileA ? fileA.name : t.uploadOptional}</span>
              <input
                type="file"
                accept=".pdf,image/png,image/jpeg,image/webp,image/tiff"
                className="hidden"
                onChange={(e) => setFileA(e.target.files?.[0] || null)}
              />
            </label>
            <textarea
              rows={4}
              value={textA}
              onChange={(e) => setTextA(e.target.value)}
              placeholder={t.pasteEarlierPlaceholder}
              className="w-full rounded-xl border border-sage-200 bg-white p-3 font-mono text-xs text-ink focus:border-sage-500 focus:outline-none"
            />
          </div>

          {/* Recent Report */}
          <div className="space-y-3 rounded-2xl border border-black/[0.06] bg-canvas/60 p-4">
            <input
              type="text"
              value={newerLabel}
              onChange={(e) => setNewerLabel(e.target.value)}
              placeholder={t.recentLabelPlaceholder}
              className="w-full rounded-xl border border-sage-200 bg-white px-3 py-2 text-xs font-semibold text-ink focus:border-sage-500 focus:outline-none"
            />
            <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-dashed border-sage-200 bg-white px-3 py-3 text-xs text-muted hover:border-sage-500">
              <UploadCloud className="h-4 w-4 text-sage-600" />
              <span>{fileB ? fileB.name : t.uploadOptional}</span>
              <input
                type="file"
                accept=".pdf,image/png,image/jpeg,image/webp,image/tiff"
                className="hidden"
                onChange={(e) => setFileB(e.target.files?.[0] || null)}
              />
            </label>
            <textarea
              rows={4}
              value={textB}
              onChange={(e) => setTextB(e.target.value)}
              placeholder={t.pasteRecentPlaceholder}
              className="w-full rounded-xl border border-sage-200 bg-white p-3 font-mono text-xs text-ink focus:border-sage-500 focus:outline-none"
            />
          </div>
        </div>

        {error && (
          <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900">
            {error}
          </div>
        )}

        <div className="mt-5 flex justify-end">
          <button
            type="button"
            disabled={loading || ((!fileA && !textA.trim()) || (!fileB && !textB.trim()))}
            onClick={() => runCompare(false)}
            className="inline-flex items-center gap-2 rounded-full bg-sage-600 px-6 py-2.5 text-xs font-semibold text-white shadow-sm transition hover:bg-sage-700 disabled:opacity-40"
          >
            {loading && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
            {t.compareBtn}
          </button>
        </div>
      </div>
    </div>
  );
}
