"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, ShieldCheck, Clock, Lock, EyeOff, Server } from "lucide-react";

interface PrivacyDrawerProps {
  open: boolean;
  onClose: () => void;
  autoPurgeHours?: number;
  contactEmail?: string;
}

export function PrivacyDrawer({
  open,
  onClose,
  autoPurgeHours = 24,
  contactEmail = "privacy@lablens.example",
}: PrivacyDrawerProps) {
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
                  Privacy &amp; Safety Architecture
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
                  <span>Session-Only Mode ({autoPurgeHours}h Auto-Purge)</span>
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
                  <span>AI &amp; OCR Data Handling</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed">
                  <strong>Groq LLM:</strong> Used strictly for plain-language
                  summaries and doctor questions, never for flagging or diagnosis.
                  Groq does not train on API traffic; Zero Data Retention (ZDR) is
                  supported via Groq Console Data Controls.
                </p>
                <p className="mt-2 text-xs leading-relaxed">
                  <strong>OCR:</strong> Digital PDFs are parsed locally. Scanned
                  PDFs/images use AWS Textract, Google Document AI, or local
                  Tesseract under zero-retention agreements.
                </p>
              </div>

              <div className="rounded-2xl border border-black/[0.07] p-4">
                <div className="flex items-center gap-2 font-semibold text-ink">
                  <EyeOff className="h-4 w-4 text-sage-600" />
                  <span>Zero Third-Party Analytics &amp; No PII in Logs</span>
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
                  <span>Clinical Guardrails &amp; Compliance Readiness</span>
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
