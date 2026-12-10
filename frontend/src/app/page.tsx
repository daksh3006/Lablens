"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Leaf, ShieldCheck, Trash2, CheckCircle2 } from "lucide-react";
import {
  analyzePastedText,
  analyzeUploadedFile,
  deleteReportNow,
  runDemoReport,
} from "@/lib/api";
import type { DeleteReceipt, ReportAnalysisResponse } from "@/types/lablens";
import { UploadStage } from "@/components/UploadStage";
import { ReportDashboard } from "@/components/ReportDashboard";
import { PrivacyDrawer } from "@/components/PrivacyDrawer";
import { AuroraBackdrop } from "@/components/reactbits/AuroraBackdrop";

export default function HomePage() {
  const [report, setReport] = useState<ReportAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [receipt, setReceipt] = useState<DeleteReceipt | null>(null);
  const [privacyOpen, setPrivacyOpen] = useState(false);

  const runTask = async (fn: () => Promise<ReportAnalysisResponse>) => {
    setLoading(true);
    setError(null);
    setReceipt(null);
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
  };

  const handleDeleteNow = async () => {
    if (!report) return;
    setDeleting(true);
    setError(null);
    try {
      const res = await deleteReportNow(report.report_id, report.session_token);
      setReceipt(res);
      setReport(null);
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
      <header className="sticky top-0 z-30 border-b border-black/[0.05] bg-canvas/75 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-sage-600 text-white shadow-sm">
              <Leaf className="h-4 w-4" />
            </div>
            <div>
              <span className="text-base font-semibold tracking-tight text-ink">
                Lablens
              </span>
              <span className="ml-2 hidden rounded-full bg-sage-100 px-2 py-0.5 text-[10px] font-semibold text-sage-700 sm:inline-block">
                Private Session
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setPrivacyOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-full border border-black/[0.08] bg-white px-3.5 py-1.5 text-xs font-medium text-ink shadow-sm transition hover:bg-sage-50"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-sage-600" />
              Privacy &amp; Safety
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
                {deleting ? "Deleting..." : "Delete my data now"}
              </motion.button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-6xl px-4 pb-20 pt-10 sm:px-6 sm:pt-14">
        <AnimatePresence>
          {receipt && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="mx-auto mb-8 flex max-w-3xl items-start gap-3 rounded-2xl border border-emerald-200 bg-emerald-50/90 p-4 text-sm text-emerald-950 shadow-sm"
            >
              <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-700" />
              <div>
                <p className="font-semibold">{receipt.message}</p>
                <p className="mt-1 font-mono text-xs text-emerald-800">
                  Report {receipt.report_id} · Storage purged:{" "}
                  {String(receipt.storage_purged)} · Database purged:{" "}
                  {String(receipt.database_purged)}
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {report ? (
          <ReportDashboard
            report={report}
            onStartOver={() => {
              setReport(null);
              setError(null);
            }}
          />
        ) : (
          <UploadStage
            loading={loading}
            error={error}
            onUploadFile={(file) => runTask(() => analyzeUploadedFile(file))}
            onAnalyzeText={(text) => runTask(() => analyzePastedText(text))}
            onRunDemo={() => runTask(() => runDemoReport())}
          />
        )}
      </main>

      <PrivacyDrawer
        open={privacyOpen}
        onClose={() => setPrivacyOpen(false)}
        autoPurgeHours={report?.privacy.auto_purge_hours ?? 24}
        contactEmail={report?.privacy.contact_email ?? "privacy@lablens.example"}
      />
    </div>
  );
}
