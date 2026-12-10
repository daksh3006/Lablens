"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Copy,
  Check,
  MessageSquareHeart,
  Sparkles,
  ShieldCheck,
  RotateCcw,
  Volume2,
  Square,
  Download,
  Printer,
  Loader2,
} from "lucide-react";
import {
  LANGUAGE_OPTIONS,
  type LanguageCode,
  type ReportAnalysisResponse,
} from "@/types/lablens";
import { UI_STRINGS } from "@/lib/i18n";
import { BiomarkerCard } from "./BiomarkerCard";
import { CountUp } from "@/components/reactbits/CountUp";

interface ReportDashboardProps {
  report: ReportAnalysisResponse;
  language: LanguageCode;
  translating?: boolean;
  onStartOver: () => void;
}

export function ReportDashboard({
  report,
  language,
  translating = false,
  onStartOver,
}: ReportDashboardProps) {
  const t = UI_STRINGS[language] || UI_STRINGS.en;
  const [filter, setFilter] = useState<"all" | "attention" | "within" | "verify">("all");
  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [ttsSupported, setTtsSupported] = useState(false);

  useEffect(() => {
    setTtsSupported(typeof window !== "undefined" && "speechSynthesis" in window);
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const attentionCount = report.counts.above + report.counts.below;
  const verifyCount =
    report.counts.verify ??
    report.biomarkers.filter((b) => b.flag === "verify").length;

  const filteredBiomarkers = report.biomarkers.filter((b) => {
    if (filter === "attention") return b.flag === "above" || b.flag === "below";
    if (filter === "within") return b.flag === "within";
    if (filter === "verify") return b.flag === "verify";
    return true;
  });

  const handleCopyQuestions = async () => {
    const text = report.explanation.questions_for_doctor
      .map((q, idx) => `${idx + 1}. ${q}`)
      .join("\n");
    await navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleToggleSpeech = () => {
    if (!ttsSupported) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }

    const langOpt = LANGUAGE_OPTIONS.find((l) => l.code === language);
    const fullText = [
      report.explanation.summary,
      t.questionsTitle + ":",
      ...report.explanation.questions_for_doctor,
    ].join(" ");

    const utterance = new SpeechSynthesisUtterance(fullText);
    if (langOpt) utterance.lang = langOpt.speechLang;
    utterance.rate = 0.96;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);

    window.speechSynthesis.cancel();
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  const handleExportSummary = () => {
    const lines: string[] = [
      `LABLENS — ${t.overviewTitle.toUpperCase()}`,
      "================================================================",
      "",
      report.explanation.summary,
      "",
      `${t.rangeCheckTitle}: ${report.counts.total} ${t.testsLabel} | ${report.counts.within} ${t.withinShort} | ${report.counts.above} ${t.aboveShort} | ${report.counts.below} ${t.belowShort}`,
      "",
      t.breakdownTitle.toUpperCase(),
      ...report.biomarkers.map((b) => {
        const desc =
          b.localized_what_it_measures ||
          b.curated_info?.what_it_measures ||
          "";
        return `- ${b.display_name}: ${b.value_text} ${b.unit || ""} (${t.refLabel} ${
          b.reference_range.raw || t.notListed
        }) -> ${b.flag.toUpperCase()}${desc ? `\n  ${t.whatMeasures}: ${desc}` : ""}`;
      }),
      "",
      t.questionsTitle.toUpperCase(),
      ...report.explanation.questions_for_doctor.map((q, i) => `${i + 1}. ${q}`),
      "",
      t.medicalDisclaimer,
    ];

    const blob = new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "lablens-summary.txt";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      {/* Top Status Strip */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-wrap items-center justify-between gap-3 print:hidden"
      >
        <div className="flex flex-wrap items-center gap-2 text-xs text-muted">
          <span className="rounded-full bg-white/90 px-3 py-1 font-medium text-ink shadow-sm border border-black/[0.06]">
            {report.is_demo ? t.sampleReportBadge : t.sessionReportBadge}
          </span>
          {translating && (
            <span className="inline-flex items-center gap-1.5 rounded-full bg-sage-50 px-3 py-1 text-xs font-medium text-sage-700">
              <Loader2 className="h-3 w-3 animate-spin" />
              {t.translatingBanner}
            </span>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {ttsSupported && (
            <button
              type="button"
              onClick={handleToggleSpeech}
              className={`inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1.5 text-xs font-medium transition ${
                speaking
                  ? "border-sage-500 bg-sage-600 text-white"
                  : "border-black/10 bg-white text-ink hover:bg-sage-50"
              }`}
            >
              {speaking ? (
                <>
                  <Square className="h-3 w-3 fill-current" />
                  {t.stopAudio}
                </>
              ) : (
                <>
                  <Volume2 className="h-3.5 w-3.5 text-sage-600" />
                  {t.listen}
                </>
              )}
            </button>
          )}

          <button
            type="button"
            onClick={handleExportSummary}
            className="inline-flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3.5 py-1.5 text-xs font-medium text-ink transition hover:bg-sage-50"
          >
            <Download className="h-3.5 w-3.5 text-sage-600" />
            {t.exportTxt}
          </button>

          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3.5 py-1.5 text-xs font-medium text-ink transition hover:bg-sage-50"
          >
            <Printer className="h-3.5 w-3.5 text-sage-600" />
            {t.printPdf}
          </button>

          <button
            type="button"
            onClick={onStartOver}
            className="inline-flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3.5 py-1.5 text-xs font-medium text-ink transition hover:bg-sage-50"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            {t.analyzeAnother}
          </button>
        </div>
      </motion.div>

      {/* Partial Extraction Warning */}
      {report.extraction_warning && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50/90 px-4 py-3 text-xs font-medium leading-relaxed text-amber-950 shadow-sm">
          {report.extraction_warning}
        </div>
      )}

      {/* Summary + Counts */}
      <motion.section
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
        className="grid gap-5 lg:grid-cols-3"
      >
        {/* Calm Summary */}
        <div className="rounded-3xl border border-black/[0.07] bg-white/90 p-6 shadow-soft backdrop-blur lg:col-span-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-sage-600" />
              <h2 className="text-lg font-semibold text-ink">
                {t.overviewTitle}
              </h2>
            </div>
            <span className="inline-flex items-center gap-1 rounded-full bg-sage-50 px-2.5 py-1 text-[11px] font-medium text-sage-700">
              <ShieldCheck className="h-3.5 w-3.5" />
              {report.explanation.mode === "groq_hybrid"
                ? t.guardrailVerified
                : t.safeTemplate}
            </span>
          </div>

          <p className="mt-3.5 text-sm leading-relaxed text-ink/90 sm:text-[15px]">
            {report.explanation.summary}
          </p>

          <p className="mt-4 rounded-xl bg-sage-50/70 px-3.5 py-2.5 text-xs text-muted">
            {t.medicalDisclaimer}
          </p>
        </div>

        {/* Deterministic Breakdown */}
        <div className="flex flex-col justify-start gap-4 self-start rounded-3xl border border-black/[0.07] bg-white/90 p-6 shadow-soft">
          <div>
            <div className="flex items-center justify-between gap-2">
              <h3 className="text-sm font-semibold text-ink">
                {t.rangeCheckTitle}
              </h3>
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] font-medium text-muted">
                {report.counts.total} {t.testsLabel}
              </span>
            </div>

            {report.counts.total > 0 && (
              <div className="mt-3 flex h-2 w-full overflow-hidden rounded-full bg-slate-100">
                {report.counts.within > 0 && (
                  <div
                    className="bg-[#137352]"
                    style={{
                      width: `${(report.counts.within / report.counts.total) * 100}%`,
                    }}
                  />
                )}
                {report.counts.above > 0 && (
                  <div
                    className="bg-[#C76524]"
                    style={{
                      width: `${(report.counts.above / report.counts.total) * 100}%`,
                    }}
                  />
                )}
                {report.counts.below > 0 && (
                  <div
                    className="bg-[#2F5597]"
                    style={{
                      width: `${(report.counts.below / report.counts.total) * 100}%`,
                    }}
                  />
                )}
                {verifyCount > 0 && (
                  <div
                    className="bg-amber-400"
                    style={{
                      width: `${(verifyCount / report.counts.total) * 100}%`,
                    }}
                  />
                )}
              </div>
            )}
          </div>

          <div className="grid grid-cols-3 gap-2.5 text-center">
            <div className="rounded-2xl bg-[#E6F4EE] px-2 py-3">
              <div className="font-mono text-xl font-semibold text-[#137352]">
                <CountUp to={report.counts.within} />
              </div>
              <div className="mt-0.5 text-[11px] font-medium text-[#137352]">
                {t.withinShort}
              </div>
            </div>
            <div className="rounded-2xl bg-[#FDF1E6] px-2 py-3">
              <div className="font-mono text-xl font-semibold text-[#A6531B]">
                <CountUp to={report.counts.above} />
              </div>
              <div className="mt-0.5 text-[11px] font-medium text-[#A6531B]">
                {t.aboveShort}
              </div>
            </div>
            <div className="rounded-2xl bg-[#EAF0FB] px-2 py-3">
              <div className="font-mono text-xl font-semibold text-[#2F5597]">
                <CountUp to={report.counts.below} />
              </div>
              <div className="mt-0.5 text-[11px] font-medium text-[#2F5597]">
                {t.belowShort}
              </div>
            </div>
          </div>

          {(verifyCount > 0 || report.counts.unknown > 0) && (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-black/[0.05] bg-slate-50/80 px-3 py-2 text-[11px] text-muted">
              {verifyCount > 0 && (
                <span className="font-medium text-amber-800">
                  {verifyCount} {t.verifyShort}
                </span>
              )}
              {report.counts.unknown > 0 && (
                <span>
                  {report.counts.unknown} {t.notListed}
                </span>
              )}
            </div>
          )}
        </div>
      </motion.section>

      {/* Questions for Your Doctor */}
      <motion.section
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, delay: 0.08 }}
        className="rounded-3xl border border-sage-200/80 bg-gradient-to-br from-white via-white to-sage-50/80 p-6 shadow-card"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <MessageSquareHeart className="h-4 w-4 text-sage-600" />
            <h2 className="text-base font-semibold text-ink">
              {t.questionsTitle}
            </h2>
          </div>
          <button
            type="button"
            onClick={handleCopyQuestions}
            className="inline-flex items-center gap-1.5 rounded-full border border-sage-200 bg-white px-3 py-1.5 text-xs font-medium text-sage-700 transition hover:bg-sage-50 print:hidden"
          >
            {copied ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-600" />
                {t.copied}
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                {t.copyQuestions}
              </>
            )}
          </button>
        </div>

        <ul className="mt-4 grid gap-2.5 sm:grid-cols-2">
          {report.explanation.questions_for_doctor.map((q, idx) => (
            <li
              key={idx}
              className="flex items-start gap-2.5 rounded-2xl border border-black/[0.05] bg-white/80 p-3.5 text-xs leading-relaxed text-ink/90"
            >
              <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-sage-100 font-mono text-[11px] font-semibold text-sage-700">
                {idx + 1}
              </span>
              <span>{q}</span>
            </li>
          ))}
        </ul>
      </motion.section>

      {/* Filter Bar + Biomarkers Grid */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-semibold text-ink">{t.breakdownTitle}</h2>

          <div className="inline-flex flex-wrap rounded-full border border-black/[0.06] bg-white/80 p-1 print:hidden">
            {[
              { id: "all", label: `${t.filterAll} (${report.counts.total})` },
              { id: "attention", label: `${t.filterOutside} (${attentionCount})` },
              { id: "within", label: `${t.filterWithin} (${report.counts.within})` },
              ...(verifyCount > 0
                ? [{ id: "verify", label: `${t.filterVerify} (${verifyCount})` }]
                : []),
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setFilter(tab.id as typeof filter)}
                className={`rounded-full px-3.5 py-1 text-xs font-medium transition ${
                  filter === tab.id
                    ? "bg-sage-600 text-white shadow-sm"
                    : "text-muted hover:text-ink"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {filteredBiomarkers.length === 0 ? (
          <div className="rounded-2xl border border-black/[0.06] bg-white/80 p-8 text-center text-sm text-muted">
            {t.noTestsMatch}
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {filteredBiomarkers.map((item, idx) => (
              <BiomarkerCard
                key={`${item.raw_name}-${idx}`}
                item={item}
                index={idx}
                language={language}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
