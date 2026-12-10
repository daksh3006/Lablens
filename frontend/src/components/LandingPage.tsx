"use client";

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  ShieldCheck,
  Sparkles,
  FileSearch,
  SlidersHorizontal,
  MessageSquareHeart,
  Lock,
  Trash2,
  EyeOff,
  CheckCircle2,
} from "lucide-react";
import { AuroraBackdrop } from "@/components/reactbits/AuroraBackdrop";
import { BlurText } from "@/components/reactbits/BlurText";
import { SpotlightCard } from "@/components/reactbits/SpotlightCard";
import { CountUp } from "@/components/reactbits/CountUp";
import { PrivacyDrawer } from "@/components/PrivacyDrawer";

const PREVIEW_TABS = {
  cbc: {
    label: "CBC Snapshot",
    items: [
      {
        name: "Hemoglobin",
        val: "12.0 g/dL",
        ref: "11.0 – 16.0",
        status: "Within Range",
        badge: "bg-[#E6F4EE] text-[#137352] border-[#BCE3D2]",
        dot: "bg-[#137352]",
        pos: 36,
      },
      {
        name: "RBC Count",
        val: "3.3 10^6/uL",
        ref: "3.5 – 5.50",
        status: "Below Range",
        badge: "bg-[#EAF0FB] text-[#2F5597] border-[#C6D6F3]",
        dot: "bg-[#2F5597]",
        pos: 18,
      },
      {
        name: "Platelets (PLT)",
        val: "256 10^3/uL",
        ref: "150 – 450",
        status: "Within Range",
        badge: "bg-[#E6F4EE] text-[#137352] border-[#BCE3D2]",
        dot: "bg-[#137352]",
        pos: 43,
      },
    ],
    question:
      "My RBC and Hematocrit are slightly below the lab's range—could hydration, nutrition, or repeat timing explain this?",
  },
  metabolic: {
    label: "Metabolic Snapshot",
    items: [
      {
        name: "Fasting Glucose",
        val: "112 mg/dL",
        ref: "70 – 99",
        status: "Above Range",
        badge: "bg-[#FDF1E6] text-[#A6531B] border-[#F4D5B8]",
        dot: "bg-[#C76524]",
        pos: 84,
      },
      {
        name: "Creatinine",
        val: "0.88 mg/dL",
        ref: "0.60 – 1.20",
        status: "Within Range",
        badge: "bg-[#E6F4EE] text-[#137352] border-[#BCE3D2]",
        dot: "bg-[#137352]",
        pos: 48,
      },
      {
        name: "ALT (SGPT)",
        val: "34 U/L",
        ref: "7 – 55",
        status: "Within Range",
        badge: "bg-[#E6F4EE] text-[#137352] border-[#BCE3D2]",
        dot: "bg-[#137352]",
        pos: 53,
      },
    ],
    question:
      "My Fasting Glucose is 112 mg/dL—should we pair this with an HbA1c or a repeat fasting check at my next visit?",
  },
} as const;

export function LandingPage() {
  const [previewKey, setPreviewKey] = useState<"cbc" | "metabolic">("cbc");
  const [privacyOpen, setPrivacyOpen] = useState(false);

  const preview = PREVIEW_TABS[previewKey];

  return (
    <div className="relative min-h-screen overflow-x-hidden">
      <AuroraBackdrop />

      {/* Top Navigation */}
      <header className="sticky top-0 z-30 border-b border-white/10 bg-[#050911]/80 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <Link
            href="/"
            className="flex items-center rounded-xl bg-white/95 px-2.5 py-1 shadow-sm transition-transform duration-200 hover:scale-[1.02]"
          >
            <Image
              src="/lablens-logo.png"
              alt="LabLens — Understand your lab report"
              width={300}
              height={94}
              priority
              className="h-9 w-auto sm:h-10"
            />
          </Link>

          <nav className="hidden items-center gap-6 text-xs font-medium text-slate-300 md:flex">
            <a href="#how-it-works" className="transition hover:text-emerald-300">
              How it works
            </a>
            <a href="#safety" className="transition hover:text-emerald-300">
              Safety &amp; Guardrails
            </a>
            <button
              type="button"
              onClick={() => setPrivacyOpen(true)}
              className="transition hover:text-emerald-300"
            >
              Privacy
            </button>
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setPrivacyOpen(true)}
              className="hidden items-center gap-1.5 rounded-full border border-white/15 bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white backdrop-blur transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-400/50 hover:bg-white/15 active:scale-[0.98] sm:inline-flex"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
              Privacy &amp; Safety
            </button>
            <Link
              href="/analyze"
              className="group inline-flex items-center gap-1.5 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-4 py-2 text-xs font-semibold text-white shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md active:scale-[0.98]"
            >
              Open Analyzer
              <ArrowRight className="h-3.5 w-3.5 transition-transform duration-200 group-hover:translate-x-0.5" />
            </Link>
          </div>
        </div>
      </header>

      <main>
        {/* Hero Section */}
        <section className="mx-auto max-w-6xl px-4 pb-16 pt-12 sm:px-6 sm:pt-20 lg:pb-24">
          <div className="grid items-center gap-12 lg:grid-cols-12">
            {/* Hero Left Copy */}
            <div className="lg:col-span-6">
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45 }}
                className="mb-5 inline-flex items-center gap-2 rounded-full border border-emerald-400/30 bg-emerald-950/60 px-3.5 py-1.5 text-xs font-medium text-emerald-200 shadow-sm backdrop-blur"
              >
                <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
                <span>Session-only · 24h auto-purge · Zero tracking</span>
              </motion.div>

              <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl lg:text-[3.25rem] lg:leading-[1.1]">
                <BlurText text="Your lab report," />
                <br />
                <span className="bg-gradient-to-r from-emerald-300 via-teal-200 to-white bg-clip-text font-serif italic font-normal text-transparent">
                  <BlurText text="translated with calm clarity." delayOffset={0.2} />
                </span>
              </h1>

              <motion.p
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.55, delay: 0.18 }}
                className="mt-5 max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg"
              >
                Stop googling confusing medical abbreviations at midnight. Upload
                a PDF or photo of your blood work—LabLens checks every number
                against your report&apos;s own reference ranges in code and turns
                it into plain language and thoughtful doctor-visit questions.
              </motion.p>

              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.55, delay: 0.28 }}
                className="mt-8 flex flex-wrap items-center gap-3.5"
              >
                <Link
                  href="/analyze"
                  className="group inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-3 text-sm font-semibold text-white shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:shadow-lg active:scale-[0.98]"
                >
                  Upload Your Lab Report
                  <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-1" />
                </Link>

                <Link
                  href="/analyze?demo=1"
                  className="group inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-400/50 hover:bg-white/15 active:scale-[0.98]"
                >
                  <Sparkles className="h-4 w-4 text-emerald-300 transition-transform duration-200 group-hover:rotate-12 group-hover:scale-110" />
                  Try Interactive Demo
                </Link>
              </motion.div>

              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.42 }}
                className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-slate-300"
              >
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                  No account needed
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                  Never diagnoses or prescribes
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                  1-click instant data deletion
                </span>
              </motion.div>
            </div>

            {/* Hero Right Interactive Preview */}
            <motion.div
              initial={{ opacity: 0, y: 20, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.65, delay: 0.12, ease: [0.22, 1, 0.36, 1] }}
              className="lg:col-span-6"
            >
              <SpotlightCard className="rounded-3xl border border-white/20 bg-white/95 p-5 shadow-soft backdrop-blur-md sm:p-6">
                {/* Preview Header + Switcher */}
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-black/[0.05] pb-4">
                  <div className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-sage-500" />
                    <span className="text-xs font-semibold text-ink">
                      Live Report Preview
                    </span>
                  </div>

                  <div className="inline-flex rounded-full bg-sage-50 p-1">
                    {(["cbc", "metabolic"] as const).map((key) => (
                      <button
                        key={key}
                        type="button"
                        onClick={() => setPreviewKey(key)}
                        className={`rounded-full px-3 py-1 text-[11px] font-medium transition ${
                          previewKey === key
                            ? "bg-white text-ink shadow-sm"
                            : "text-muted hover:text-ink"
                        }`}
                      >
                        {PREVIEW_TABS[key].label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Biomarker Preview Rows */}
                <div className="mt-4 space-y-3">
                  {preview.items.map((item) => (
                    <div
                      key={item.name}
                      className="rounded-2xl border border-slate-200/80 bg-slate-50/90 p-3.5 transition-all duration-200 hover:translate-x-1 hover:border-emerald-300 hover:bg-white hover:shadow-sm"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div>
                          <div className="text-sm font-semibold text-ink">
                            {item.name}
                          </div>
                          <div className="mt-0.5 font-mono text-xs text-muted">
                            {item.val}{" "}
                            <span className="text-muted/70">
                              (Ref: {item.ref})
                            </span>
                          </div>
                        </div>
                        <span
                          className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${item.badge}`}
                        >
                          <span className={`h-1.5 w-1.5 rounded-full ${item.dot}`} />
                          {item.status}
                        </span>
                      </div>

                      <div className="relative mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-200/70">
                        <div className="absolute inset-y-0 left-[25%] right-[25%] rounded-full bg-emerald-200/80" />
                        <motion.div
                          key={`${previewKey}-${item.name}`}
                          initial={{ left: "50%" }}
                          animate={{ left: `${item.pos}%` }}
                          transition={{ type: "spring", stiffness: 120, damping: 16 }}
                          className={`absolute top-1/2 h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white shadow-sm ${item.dot}`}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                {/* Doctor Question Preview */}
                <div className="mt-4 rounded-2xl border border-sage-200/80 bg-sage-50/75 p-3.5">
                  <div className="flex items-center gap-1.5 text-[11px] font-semibold text-sage-700">
                    <MessageSquareHeart className="h-3.5 w-3.5" />
                    Suggested Doctor Question
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-ink/90">
                    &ldquo;{preview.question}&rdquo;
                  </p>
                </div>
              </SpotlightCard>
            </motion.div>
          </div>
        </section>

        {/* Calm Stats Strip */}
        <section className="border-y border-white/10 bg-[#080F1A]/80 backdrop-blur-md">
          <div className="mx-auto grid max-w-6xl grid-cols-2 gap-6 px-4 py-8 sm:px-6 md:grid-cols-4">
            {[
              { value: 35, suffix: "+", label: "Curated lab biomarkers" },
              { value: 100, suffix: "%", label: "Deterministic range flags" },
              { value: 24, suffix: "h", label: "Auto-purge data lifetime" },
              { value: 0, suffix: "", label: "Third-party trackers" },
            ].map((stat) => (
              <div key={stat.label} className="text-center md:text-left">
                <div className="font-mono text-2xl font-semibold text-white sm:text-3xl">
                  <CountUp to={stat.value} />
                  <span className="text-emerald-400">{stat.suffix}</span>
                </div>
                <div className="mt-1 text-xs text-slate-300">{stat.label}</div>
              </div>
            ))}
          </div>
        </section>

        {/* How It Works */}
        <section
          id="how-it-works"
          className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-24"
        >
          <div className="mx-auto max-w-2xl text-center">
            <span className="text-xs font-semibold uppercase tracking-widest text-emerald-400">
              How It Works
            </span>
            <h2 className="mt-2 text-3xl font-semibold tracking-tight text-white sm:text-4xl">
              Three calm steps from{" "}
              <span className="bg-gradient-to-r from-emerald-300 to-teal-200 bg-clip-text font-serif italic font-normal text-transparent">
                confusing numbers
              </span>{" "}
              to clarity
            </h2>
          </div>

          <div className="mt-12 grid gap-5 md:grid-cols-3">
            {[
              {
                step: "01",
                icon: FileSearch,
                title: "Upload PDF, Photo, or Paste Text",
                desc: "Drop a digital lab PDF or a phone photo of a printed report. Patient headers like name and phone are stripped before explanation.",
              },
              {
                step: "02",
                icon: SlidersHorizontal,
                title: "Deterministic Range Checking",
                desc: "Every value is compared strictly in Python code against your report's printed reference range—never guessed by an AI model.",
              },
              {
                step: "03",
                icon: MessageSquareHeart,
                title: "Calm Summary & Doctor Questions",
                desc: "Read curated \"what it measures\" notes and copy thoughtful, non-alarmist questions to bring to your clinician.",
              },
            ].map((card, i) => (
              <motion.div
                key={card.step}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.25 }}
                transition={{ duration: 0.45, delay: i * 0.08 }}
              >
                <SpotlightCard className="group h-full rounded-3xl border border-white/20 bg-white/95 p-6 shadow-card transition-all duration-300 hover:-translate-y-1.5 hover:border-emerald-300 hover:shadow-soft">
                  <div className="flex items-center justify-between">
                    <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-sage-50 text-sage-600 transition-transform duration-300 group-hover:scale-110 group-hover:bg-sage-100">
                      <card.icon className="h-5 w-5" />
                    </div>
                    <span className="font-mono text-xs font-semibold text-muted/60">
                      {card.step}
                    </span>
                  </div>
                  <h3 className="mt-5 text-base font-semibold text-ink">
                    {card.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted">
                    {card.desc}
                  </p>
                </SpotlightCard>
              </motion.div>
            ))}
          </div>
        </section>

        {/* Safety & Privacy Bento */}
        <section
          id="safety"
          className="mx-auto max-w-6xl px-4 pb-16 sm:px-6 sm:pb-24"
        >
          <div className="rounded-3xl border border-white/20 bg-white/95 p-6 shadow-soft backdrop-blur-md sm:p-10">
            <div className="max-w-2xl">
              <span className="text-xs font-semibold uppercase tracking-widest text-sage-600">
                Safety &amp; Privacy First
              </span>
              <h2 className="mt-2 text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
                Built to inform calmly—never to diagnose or retain your data
              </h2>
            </div>

            <div className="mt-8 grid gap-4 sm:grid-cols-2">
              {[
                {
                  icon: ShieldCheck,
                  title: "Two-Stage Output Guardrail",
                  desc: "Every generated summary passes through deterministic keyword rules plus a safety classifier blocking diagnosis language, drug names, or dismissive phrasing.",
                },
                {
                  icon: Trash2,
                  title: "One-Click \"Delete my data now\"",
                  desc: "Hard-deletes both your uploaded file from encrypted storage and parsed results from the database immediately—with 24-hour auto-expiry by default.",
                },
                {
                  icon: Lock,
                  title: "Curated Knowledge as Source of Truth",
                  desc: "Biomarker explanations come from structured, review-tracked descriptions rather than free-form generation.",
                },
                {
                  icon: EyeOff,
                  title: "Zero Analytics & PII-Redacted Logs",
                  desc: "No third-party trackers on report pages, no account sign-up wall, and automatic PII stripping before language-model calls.",
                },
              ].map((item) => (
                <div
                  key={item.title}
                  className="rounded-2xl border border-slate-200/80 bg-slate-50/90 p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-300 hover:bg-white hover:shadow-card"
                >
                  <div className="flex items-center gap-2.5 text-sm font-semibold text-ink">
                    <item.icon className="h-4 w-4 text-sage-600" />
                    <span>{item.title}</span>
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-muted sm:text-sm">
                    {item.desc}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Bottom CTA */}
        <section className="mx-auto max-w-5xl px-4 pb-20 sm:px-6">
          <SpotlightCard className="rounded-3xl border border-emerald-200/80 bg-white/95 p-8 text-center shadow-soft sm:p-12">
            <h2 className="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
              Ready to understand your report{" "}
              <span className="bg-gradient-to-r from-emerald-600 to-teal-500 bg-clip-text font-serif italic font-normal text-transparent">
                without the guesswork?
              </span>
            </h2>
            <p className="mx-auto mt-3 max-w-xl text-sm text-muted sm:text-base">
              Start in seconds with a sample panel or upload your own lab report.
              No login required.
            </p>
            <div className="mt-7 flex flex-wrap items-center justify-center gap-3.5">
              <Link
                href="/analyze"
                className="group inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-3 text-sm font-semibold text-white shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-lg active:scale-[0.98]"
              >
                Analyze My Report Now
                <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-1" />
              </Link>
              <Link
                href="/analyze?demo=1"
                className="group inline-flex items-center gap-2 rounded-full border border-emerald-200 bg-white px-5 py-3 text-sm font-semibold text-sage-700 transition-all duration-200 hover:-translate-y-0.5 hover:border-emerald-300 hover:bg-sage-50 hover:shadow-md active:scale-[0.98]"
              >
                <Sparkles className="h-4 w-4 text-sage-600 transition-transform duration-200 group-hover:rotate-12" />
                Launch Interactive Demo
              </Link>
            </div>
          </SpotlightCard>
        </section>
      </main>

      <footer className="border-t border-white/10 bg-[#050911]/80 py-6 text-center text-xs text-slate-400 backdrop-blur">
        LabLens is an educational tool and does not provide medical diagnoses or
        treatment advice. Always consult your clinician.
      </footer>

      <PrivacyDrawer open={privacyOpen} onClose={() => setPrivacyOpen(false)} />
    </div>
  );
}
