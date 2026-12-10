import type {
  ComparisonResponse,
  DeleteReceipt,
  LanguageCode,
  ReportAnalysisResponse,
} from "@/types/lablens";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function parseError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (body?.detail) return String(body.detail);
  } catch {
    // ignore
  }
  return `Request failed (${res.status})`;
}

export async function runDemoReport(
  language: LanguageCode = "en",
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const headers: HeadersInit = {};
  if (sessionToken) headers["X-Session-Token"] = sessionToken;
  const res = await fetch(
    `${API_BASE}/api/reports/demo?language=${encodeURIComponent(language)}`,
    { method: "POST", headers }
  );
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function analyzeUploadedFile(
  file: File,
  language: LanguageCode = "en",
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const form = new FormData();
  form.append("file", file);
  form.append("language", language);
  const headers: HeadersInit = {};
  if (sessionToken) headers["X-Session-Token"] = sessionToken;

  const res = await fetch(`${API_BASE}/api/reports/analyze`, {
    method: "POST",
    headers,
    body: form,
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function analyzePastedText(
  reportText: string,
  language: LanguageCode = "en",
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const headers: HeadersInit = { "Content-Type": "application/json" };
  if (sessionToken) headers["X-Session-Token"] = sessionToken;

  const res = await fetch(`${API_BASE}/api/reports/analyze-text`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      report_text: reportText,
      session_token: sessionToken,
      language,
    }),
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function deleteReportNow(
  reportId: string,
  sessionToken: string
): Promise<DeleteReceipt> {
  const res = await fetch(`${API_BASE}/api/reports/${encodeURIComponent(reportId)}`, {
    method: "DELETE",
    headers: { "X-Session-Token": sessionToken },
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function compareReports(params: {
  fileA?: File | null;
  fileB?: File | null;
  textA?: string;
  textB?: string;
  olderLabel?: string;
  newerLabel?: string;
  language?: LanguageCode;
  useDemo?: boolean;
}): Promise<ComparisonResponse> {
  const form = new FormData();
  if (params.fileA) form.append("file_a", params.fileA);
  if (params.fileB) form.append("file_b", params.fileB);
  if (params.textA) form.append("text_a", params.textA);
  if (params.textB) form.append("text_b", params.textB);
  form.append("older_label", params.olderLabel || "Earlier Report");
  form.append("newer_label", params.newerLabel || "Recent Report");
  form.append("language", params.language || "en");
  form.append("use_demo", params.useDemo ? "true" : "false");

  const res = await fetch(`${API_BASE}/api/reports/compare`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}
