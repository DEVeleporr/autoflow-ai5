export type Invoice = {
  id: string;
  number: string;
  vendor: string;
  po: string;
  issued: string;
  currency: string;
  cents: number;
  tax: number;
  flags: string[];
  recommendation: string;
  state: string;
  source: string;
  owner: string;
  created: string;
};
export type RecordRow = Record<string, string | number>;
export type Workspace = {
  analytics: {
    states: Record<string, number>;
    posted_by_currency: Record<string, number>;
    exceptions: Record<string, number>;
    retried_jobs: number;
  };
  user: { email: string; role: string };
  invoices: Invoice[];
  totals: { state: string; count: number }[];
  jobs: RecordRow[];
  events: RecordRow[];
  vendors: RecordRow[];
  orders: RecordRow[];
  ledger: RecordRow[];
  users: RecordRow[];
  settings: Record<string, string>;
  robot: string;
  ai: string;
};
export function amount(cents: number, currency: string) {
  if (cents < 0 || !["USD", "GBP", "EUR"].includes(currency))
    return "Unverified";
  return new Intl.NumberFormat("en-US", { style: "currency", currency }).format(
    cents / 100,
  );
}
export async function request(path: string, method = "GET", body?: unknown) {
  const headers: Record<string, string> = {};
  const token = sessionStorage.getItem("autoflow");
  if (token) headers.Authorization = "Bearer " + token;
  if (body !== undefined && !(body instanceof Blob))
    headers["Content-Type"] = "application/json";
  const res = await fetch("/api/" + path, {
    method,
    headers,
    body: body instanceof Blob ? body : JSON.stringify(body),
  });
  if (!res.ok) {
    if (res.status === 401 && token) {
      sessionStorage.removeItem("autoflow");
      window.dispatchEvent(new Event("signedout"));
    }
    const detail = (await res.json().catch(() => ({}))).detail;
    throw new Error(
      typeof detail === "string"
        ? detail
        : "Request failed. Check the fields and try again.",
    );
  }
  return res;
}
export async function download(path: string, filename: string) {
  const url = URL.createObjectURL(await (await request(path)).blob());
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
}
