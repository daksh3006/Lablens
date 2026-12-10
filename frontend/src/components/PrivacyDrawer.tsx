"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, ShieldCheck, Clock, Lock, EyeOff, Server } from "lucide-react";
import type { LanguageCode } from "@/types/lablens";
import { UI_STRINGS } from "@/lib/i18n";

interface PrivacyDrawerProps {
  open: boolean;
  onClose: () => void;
  language?: LanguageCode;
  autoPurgeHours?: number;
  contactEmail?: string;
}

export function PrivacyDrawer({
  open,
  onClose,
  language = "en",
  autoPurgeHours = 24,
  contactEmail = "privacy@lablens.example",
}: PrivacyDrawerProps) {
  const t = UI_STRINGS[language] || UI_STRINGS.en;
  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 z-40 bg-ink/25 backdrop-blur-[2px]"
          />
          <motion.aside
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", stiffness: 280, damping: 30 }}
            className="fixed inset-y-0 right-0 z-50 w-full max-w-md overflow-y-auto border-l border-black/10 bg-white p-6 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-black/[0.06] pb-4">
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-5 w-5 text-sage-600" />
                <h2 className="text-lg font-semibold text-ink">
                  {t.privacyTitle}
                </h2>
              </div>
              <button
                type="button"
                onClick={onClose}
                className="rounded-full p-1.5 text-muted hover:bg-sage-50 hover:text-ink"
                aria-label="Close privacy panel"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="mt-5 space-y-4 text-sm text-muted">
              <div className="rounded-2xl bg-sage-50/80 p-4">
                <div className="flex items-center gap-2 font-semibold text-ink">
                  <Clock className="h-4 w-4 text-sage-600" />
                  <span>{t.privacySessionTitle} ({autoPurgeHours}h)</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed">
                  No account is created. Uploaded files are stored encrypted and
                  automatically expire after {autoPurgeHours} hours—or immediately
                  when you press <strong>&ldquo;Delete my data now&rdquo;</strong>.
                </p>
              </div>

              <div className="rounded-2xl border border-black/[0.07] p-4">
                <div className="flex items-center gap-2 font-semibold text-ink">
                  <Server className="h-4 w-4 text-sage-600" />
                  <span>{t.privacyAiTitle}</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed">
                  <strong>Language Model:</strong> Used strictly for plain-language
                  summaries and doctor questions, never for flagging or diagnosis,
                  under a no-training and zero-data-retention (ZDR) policy.
                </p>
                <p className="mt-2 text-xs leading-relaxed">
                  <strong>Document Extraction:</strong> Digital PDFs and scanned
                  reports are processed strictly for text extraction under
                  zero-retention agreements and discarded after analysis.
                </p>
              </div>

              <div className="rounded-2xl border border-black/[0.07] p-4">
                <div className="flex items-center gap-2 font-semibold text-ink">
                  <EyeOff className="h-4 w-4 text-sage-600" />
                  <span>{t.privacyAnalyticsTitle}</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed">
                  Report pages include zero third-party analytics or ad trackers.
                  Patient header lines (name, phone, MRN, email) are stripped
                  before LLM calls, and application logs redact PII automatically.
                </p>
              </div>

              <div className="rounded-2xl border border-black/[0.07] p-4">
                <div className="flex items-center gap-2 font-semibold text-ink">
                  <Lock className="h-4 w-4 text-sage-600" />
                  <span>{t.privacyGuardrailTitle}</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed">
                  All range flags (<code>within</code>, <code>below</code>,{" "}
                  <code>above</code>) are computed deterministically in code. A
                  two-stage guardrail blocks diagnosis language, drug names, or
                  dismissive advice. Designed with India DPDP Act 2023, EU GDPR,
                  and US HIPAA regional residency &amp; BAA controls in mind.
                </p>
              </div>

              <p className="pt-2 text-xs text-muted/80">
                Privacy inquiries: <span className="font-mono">{contactEmail}</span>
              </p>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
