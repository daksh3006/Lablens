"use client";

import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  ShieldCheck,
  Trash2,
  CheckCircle2,
  X,
  ArrowLeft,
  FileText,
  GitCompareArrows,
  Languages,
} from "lucide-react";
import {
  analyzePastedText,
  analyzeUploadedFile,
  deleteReportNow,
  runDemoReport,
  translateReport,
} from "@/lib/api";
import { UI_STRINGS } from "@/lib/i18n";
import {
  LANGUAGE_OPTIONS,
  type LanguageCode,
  type ReportAnalysisResponse,
} from "@/types/lablens";
import { UploadStage } from "@/components/UploadStage";
import { ReportDashboard } from "@/components/ReportDashboard";
import { CompareStage } from "@/components/CompareStage";
import { PrivacyDrawer } from "@/components/PrivacyDrawer";
import { AuroraBackdrop } from "@/components/reactbits/AuroraBackdrop";

function AnalyzeWorkspace() {
  const searchParams = useSearchParams();
  const autoDemoTriggered = useRef(false);

  const [workspaceTab, setWorkspaceTab] = useState<"single" | "compare">("single");
  const [language, setLanguage] = useState<LanguageCode>("en");
  const [report, setReport] = useState<ReportAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [translating, setTranslating] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [deletedToast, setDeletedToast] = useState(false);
  const [privacyOpen, setPrivacyOpen] = useState(false);

  const t = UI_STRINGS[language] || UI_STRINGS.en;

  useEffect(() => {
    if (!deletedToast) return;
    const timer = setTimeout(() => setDeletedToast(false), 3500);
    return () => clearTimeout(timer);
  }, [deletedToast]);

  const runTask = useCallback(async (fn: () => Promise<ReportAnalysisResponse>) => {
    setLoading(true);
    setError(null);
    setDeletedToast(false);
    try {
      const data = await fn();
      setReport(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong analyzing your report."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (searchParams.get("demo") === "1" && !autoDemoTriggered.current) {
      autoDemoTriggered.current = true;
      void runTask(() => runDemoReport("en"));
    }
  }, [searchParams, runTask]);

  const handleLanguageChange = async (nextLang: LanguageCode) => {
    setLanguage(nextLang);
    if (!report) return;
    setTranslating(true);
    setError(null);
    try {
      const updated = await translateReport(
        report.report_id,
        report.session_token,
        nextLang
      );
      setReport(updated);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not translate report."
      );
    } finally {
      setTranslating(false);
    }
  };

  const handleDeleteNow = async () => {
    if (!report) return;
    setDeleting(true);
    setError(null);
    try {
      await deleteReportNow(report.report_id, report.session_token);
      setReport(null);
      setDeletedToast(true);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete data.");
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="relative min-h-screen">
      <AuroraBackdrop />
      {/* Top Bar */}
      <header className="sticky top-0 z-30 border-b border-white/10 bg-[#050911]/80 backdrop-blur-md print:hidden">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-2 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <Link
              href="/"
              className="flex items-center rounded-xl bg-white/95 px-2.5 py-1 shadow-sm transition-transform duration-200 hover:scale-[1.02]"
              aria-label="Back to LabLens landing page"
            >
              <Image
                src="/lablens-logo.png"
                alt="LabLens"
                width={300}
                height={94}
                priority
                className="h-9 w-auto sm:h-10"
              />
            </Link>
            <span className="hidden rounded-full border border-emerald-400/30 bg-emerald-950/60 px-2.5 py-0.5 text-[10px] font-semibold text-emerald-200 lg:inline-block">
              {t.privateSession}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Global Language Selector */}
            <label className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/95 px-3 py-1.5 text-xs text-muted shadow-sm transition hover:border-emerald-300">
              <Languages className="h-3.5 w-3.5 text-sage-600" />
              <select
                value={language}
                disabled={translating}
                onChange={(e) => void handleLanguageChange(e.target.value as LanguageCode)}
                aria-label="Page and report language"
                className="bg-transparent text-xs font-medium text-ink focus:outline-none disabled:opacity-60"
              >
                {LANGUAGE_OPTIONS.map((opt) => (
                  <option key={opt.code} value={opt.code}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </label>

            <Link
              href="/"
              className="hidden items-center gap-1 rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-xs font-medium text-white backdrop-blur transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-400/50 hover:bg-white/15 md:inline-flex"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              {t.home}
            </Link>

            <button
              type="button"
              onClick={() => setPrivacyOpen(true)}
              className="hidden items-center gap-1.5 rounded-full border border-white/15 bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white backdrop-blur transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-400/50 hover:bg-white/15 sm:inline-flex"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
              {t.privacySafety}
            </button>

            {report && (
              <motion.button
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                type="button"
                disabled={deleting}
                onClick={handleDeleteNow}
                className="inline-flex items-center gap-1.5 rounded-full bg-rose-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-rose-700 disabled:opacity-50"
              >
                <Trash2 className="h-3.5 w-3.5" />
                {deleting ? t.deleting : t.deleteMyData}
              </motion.button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-6xl px-4 pb-20 pt-8 sm:px-6 sm:pt-12">
        {/* Single vs Compare switcher */}
        {!report && (
          <div className="mb-8 flex justify-center print:hidden">
            <div className="inline-flex rounded-full border border-white/15 bg-white/95 p-1 shadow-sm backdrop-blur">
              <button
                type="button"
                onClick={() => setWorkspaceTab("single")}
                className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-xs font-semibold transition-all duration-200 ${
                  workspaceTab === "single"
                    ? "bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-sm"
                    : "text-muted hover:text-ink"
                }`}
              >
                <FileText className="h-3.5 w-3.5" />
                {t.singleReport}
              </button>
              <button
                type="button"
                onClick={() => setWorkspaceTab("compare")}
                className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-xs font-semibold transition-all duration-200 ${
                  workspaceTab === "compare"
                    ? "bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-sm"
                    : "text-muted hover:text-ink"
                }`}
              >
                <GitCompareArrows className="h-3.5 w-3.5" />
                {t.compareDates}
              </button>
            </div>
          </div>
        )}

        {report ? (
          <ReportDashboard
            report={report}
            language={language}
            translating={translating}
            onStartOver={() => {
              setReport(null);
              setError(null);
            }}
          />
        ) : workspaceTab === "compare" ? (
          <CompareStage language={language} />
        ) : (
          <UploadStage
            loading={loading}
            error={error}
            language={language}
            onUploadFile={(file) => runTask(() => analyzeUploadedFile(file, language))}
            onAnalyzeText={(text) => runTask(() => analyzePastedText(text, language))}
            onRunDemo={() => runTask(() => runDemoReport(language))}
          />
        )}
      </main>

      <PrivacyDrawer
        open={privacyOpen}
        onClose={() => setPrivacyOpen(false)}
        language={language}
        autoPurgeHours={report?.privacy.auto_purge_hours ?? 24}
        contactEmail={report?.privacy.contact_email ?? "privacy@lablens.example"}
      />

      {/* Pop-up toast when data is deleted */}
      <AnimatePresence>
        {deletedToast && (
          <motion.div
            initial={{ opacity: 0, y: 18, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 12, scale: 0.96 }}
            role="status"
            aria-live="polite"
            className="fixed bottom-6 right-6 z-50 flex items-center gap-2.5 rounded-full border border-emerald-200 bg-white/95 px-4 py-2.5 text-sm font-medium text-ink shadow-soft backdrop-blur print:hidden"
          >
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
            <span>{t.dataDeleted}</span>
            <button
              type="button"
              onClick={() => setDeletedToast(false)}
              className="ml-1 rounded-full p-0.5 text-muted hover:bg-sage-50 hover:text-ink"
              aria-label="Dismiss notification"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default function AnalyzePage() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-canvas" />}>
      <AnalyzeWorkspace />
    </Suspense>
  );
}
