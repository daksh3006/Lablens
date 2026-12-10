"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, BookOpen, ShieldAlert, CheckCircle2 } from "lucide-react";
import type { FlagStatus, LanguageCode, ParsedBiomarker } from "@/types/lablens";
import { UI_STRINGS } from "@/lib/i18n";
import { SpotlightCard } from "@/components/reactbits/SpotlightCard";

const FLAG_STYLES: Record<
  FlagStatus,
  { pill: string; dot: string; spotlight: string }
> = {
  within: {
    pill: "bg-[#E6F4EE] text-[#137352] border-[#BCE3D2]",
    dot: "bg-[#137352]",
    spotlight: "rgba(19, 115, 82, 0.08)",
  },
  above: {
    pill: "bg-[#FDF1E6] text-[#A6531B] border-[#F4D5B8]",
    dot: "bg-[#C76524]",
    spotlight: "rgba(199, 101, 36, 0.09)",
  },
  below: {
    pill: "bg-[#EAF0FB] text-[#2F5597] border-[#C6D6F3]",
    dot: "bg-[#2F5597]",
    spotlight: "rgba(47, 85, 151, 0.09)",
  },
  unknown: {
    pill: "bg-[#EFF2F0] text-[#52605B] border-[#D9E0DC]",
    dot: "bg-[#6E7D78]",
    spotlight: "rgba(110, 125, 120, 0.07)",
  },
  verify: {
    pill: "bg-amber-50 text-amber-900 border-amber-200",
    dot: "bg-amber-500",
    spotlight: "rgba(217, 119, 6, 0.10)",
  },
};

export function BiomarkerCard({
  item,
  index,
  language = "en",
}: {
  item: ParsedBiomarker;
  index: number;
  language?: LanguageCode;
}) {
  const [expanded, setExpanded] = useState(
    item.flag === "above" || item.flag === "below" || item.flag === "verify"
  );
  const t = UI_STRINGS[language] || UI_STRINGS.en;
  const style = FLAG_STYLES[item.flag] || FLAG_STYLES.unknown;

  const flagLabel =
    item.flag === "within"
      ? t.flagWithin
      : item.flag === "above"
      ? t.flagAbove
      : item.flag === "below"
      ? t.flagBelow
      : item.flag === "verify"
      ? t.flagVerify
      : t.flagUnknown;

  const hasLow = item.reference_range.low !== null;
  const hasHigh = item.reference_range.high !== null;
  const bandClass =
    hasLow && hasHigh
      ? "left-[25%] right-[25%]"
      : !hasLow && hasHigh
      ? "left-0 right-[35%]"
      : "left-[35%] right-0";

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, delay: Math.min(index * 0.04, 0.3) }}
    >
      <SpotlightCard
        spotlightColor={style.spotlight}
        className="rounded-2xl border border-black/[0.07] bg-white/90 p-5 shadow-card transition-all duration-300 hover:-translate-y-0.5 hover:shadow-soft"
      >
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0 flex-1">
            <span className="text-[11px] font-medium uppercase tracking-wider text-muted/80">
              {item.panel}
            </span>
            <h3 className="mt-0.5 text-base font-semibold leading-snug text-ink">
              {item.display_name}
            </h3>
          </div>

          <span
            className={`inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-1 text-xs font-semibold ${style.pill}`}
          >
            <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
            {flagLabel}
          </span>
        </div>

        {/* Numeric Value & Reference */}
        <div className="mt-4 flex flex-wrap items-baseline justify-between gap-2">
          <div className="flex items-baseline gap-1.5">
            <span className="font-mono text-2xl font-semibold tracking-tight text-ink">
              {item.value_text}
            </span>
            {item.unit && (
              <span className="font-mono text-xs text-muted">{item.unit}</span>
            )}
            {item.printed_flag && (
              <span className="ml-1 rounded-md border border-slate-200 bg-slate-50 px-1.5 py-0.5 font-mono text-[10px] font-semibold text-slate-700">
                {t.labFlagLabel} {item.printed_flag}
              </span>
            )}
          </div>
          <span className="font-mono text-xs text-muted">
            {t.refLabel} {item.reference_range.raw || t.notListed}
          </span>
        </div>

        {/* Visual Deterministic Range Bar */}
        {item.range_position !== null && (
          <div className="mt-3.5">
            <div className="relative h-2 w-full overflow-hidden rounded-full bg-slate-100">
              <div
                className={`absolute inset-y-0 rounded-full bg-emerald-100/90 ${bandClass}`}
              />
              <motion.div
                initial={{ left: "50%" }}
                animate={{ left: `${Math.round(item.range_position * 100)}%` }}
                transition={{ type: "spring", stiffness: 120, damping: 16 }}
                className={`absolute top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white shadow-sm ${style.dot}`}
              />
            </div>
            {hasLow && hasHigh ? (
              <div className="mt-1 flex justify-between text-[10px] text-muted/70">
                <span>{t.lowerLabel}</span>
                <span>{t.bandLabel}</span>
                <span>{t.higherLabel}</span>
              </div>
            ) : !hasLow && hasHigh ? (
              <div className="mt-1 flex justify-between text-[10px] text-muted/70">
                <span>{t.bandLabel}</span>
                <span>{t.higherLabel}</span>
              </div>
            ) : (
              <div className="mt-1 flex justify-between text-[10px] text-muted/70">
                <span>{t.lowerLabel}</span>
                <span>{t.bandLabel}</span>
              </div>
            )}
          </div>
        )}

        {item.flag === "verify" && (
          <div className="mt-3 rounded-xl border border-amber-200/80 bg-amber-50/75 px-3 py-2 text-[11px] leading-relaxed text-amber-900">
            <span className="font-semibold">{t.flagVerify}:</span>{" "}
            {item.verification_reason ||
              "This value or unit looks unusual for this test—please check it against your paper report."}
          </div>
        )}

        {item.raw_line && (
          <div className="mt-2.5 truncate rounded-lg bg-slate-50/90 px-2.5 py-1 font-mono text-[10px] text-muted/85" title={item.raw_line}>
            <span className="font-sans font-medium text-muted">{t.sourceLineLabel}</span>{" "}
            {item.raw_line}
          </div>
        )}

        {/* Expandable Curated "What it measures" */}
        <div className="mt-4 border-t border-black/[0.05] pt-3">
          <button
            type="button"
            onClick={() => setExpanded((prev) => !prev)}
            className="flex w-full items-center justify-between text-left text-xs font-medium text-sage-700 hover:text-sage-600"
          >
            <span className="inline-flex items-center gap-1.5">
              <BookOpen className="h-3.5 w-3.5" />
              {t.whatMeasures}
            </span>
            <ChevronDown
              className={`h-4 w-4 transition-transform ${expanded ? "rotate-180" : ""}`}
            />
          </button>

          <AnimatePresence initial={false}>
            {expanded && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                className="overflow-hidden"
              >
                {item.curated_info ? (
                  <div className="mt-2.5 space-y-2 text-xs leading-relaxed text-muted">
                    <p>
                      {item.localized_what_it_measures ||
                        item.curated_info.what_it_measures}
                    </p>
                    <p className="text-[11px] text-muted/85">
                      <span className="font-semibold text-ink">{t.whyOrdered}</span>{" "}
                      {item.localized_why_ordered || item.curated_info.why_ordered}
                    </p>
                    <div className="pt-1">
                      {item.curated_info.review_status === "clinician_reviewed" ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-sage-50 px-2 py-0.5 text-[10px] font-medium text-sage-700">
                          <CheckCircle2 className="h-3 w-3" />
                          {t.clinicianReviewed}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-[10px] font-medium text-amber-800">
                          <ShieldAlert className="h-3 w-3" />
                          {t.pendingReview}
                        </span>
                      )}
                    </div>
                  </div>
                ) : (
                  <p className="mt-2.5 text-xs leading-relaxed text-muted">
                    {t.noCuratedFallback}
                  </p>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </SpotlightCard>
    </motion.div>
  );
}
