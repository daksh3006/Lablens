import type { DeleteReceipt, ReportAnalysisResponse } from "@/types/lablens";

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
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const headers: HeadersInit = {};
  if (sessionToken) headers["X-Session-Token"] = sessionToken;
  const res = await fetch(`${API_BASE}/api/reports/demo`, {
    method: "POST",
    headers,
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function analyzeUploadedFile(
  file: File,
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const form = new FormData();
  form.append("file", file);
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
  sessionToken?: string | null
): Promise<ReportAnalysisResponse> {
  const headers: HeadersInit = { "Content-Type": "application/json" };
  if (sessionToken) headers["X-Session-Token"] = sessionToken;

  const res = await fetch(`${API_BASE}/api/reports/analyze-text`, {
    method: "POST",
    headers,
    body: JSON.stringify({ report_text: reportText, session_token: sessionToken }),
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
