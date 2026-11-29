import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  ArrowUpRight,
  Bell,
  Boxes,
  Check,
  ChevronRight,
  CircleDollarSign,
  ClipboardCheck,
  FileStack,
  FileText,
  GitBranch,
  Layers3,
  LayoutDashboard,
  LogOut,
  Menu,
  PanelTop,
  Plus,
  Radio,
  Search,
  Settings2,
  ShieldCheck,
  Sparkles,
  Upload,
  X,
} from "lucide-react";
import {
  amount,
  download,
  request,
  type Invoice,
  type Workspace,
  type RecordRow,
} from "./api";
import "./style.css";

function Brand() {
  return (
    <span className="brand">
      <span className="mark">
        <Layers3 size={22} />
      </span>
      AutoFlow <em>AI</em>
    </span>
  );
}
function WorkflowArt() {
  return (
    <div className="art" aria-label="Illustration of invoice routing">
      <div className="arthead">
        <GitBranch size={17} /> Invoice workflow <span className="led" />
      </div>
      <div className="pathway">
        <div className="paper back" />
        <div className="paper">
          <FileText />
          <small>INVOICE</small>
          <b>Northstar Supply</b>
          <hr />
          <i />
          <i />
          <strong>$2,480.00</strong>
        </div>
        <div className="wire" />
        <div className="stamp">
          <ShieldCheck /> Matched
        </div>
      </div>
      <div className="artfoot">
        <span>Intake</span>
        <ChevronRight />
        <span>Validate</span>
        <ChevronRight />
        <span>Post to ERP</span>
      </div>
    </div>
  );
}
function Entry({ enter }: { enter: () => void }) {
  const [mode, setMode] = useState("home"),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setError("");
    const fields = Object.fromEntries(new FormData(e.currentTarget));
    try {
      if (mode === "register") await request("auth/register", "POST", fields);
      const data = await (await request("auth/login", "POST", fields)).json();
      sessionStorage.setItem("autoflow", data.token);
      enter();
    } catch (e) {
      setError(String(e instanceof Error ? e.message : e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="landing">
      <header>
        <Brand />
        <button className="ghost" onClick={() => setMode("login")}>
          Sign in <ArrowUpRight />
        </button>
      </header>
      <main className="hero">
        <div>
          {mode === "home" ? (
            <>
              <div className="eyebrow">
                <span className="led" /> INVOICE OPERATIONS
              </div>
              <h1>
                Invoice control,
                <br />
                <em>from end to end.</em>
              </h1>
              <p>
                Match incoming invoices, resolve exceptions and follow every
                posting from one automation workspace.
              </p>
              <button onClick={() => setMode("login")}>
                Open workspace <ArrowRight />
              </button>
            </>
          ) : (
            <form className="auth" onSubmit={submit}>
              <h1>
                {mode === "login" ? "Welcome back." : "Create an account."}
              </h1>
              <label>
                Email address
                <input
                  name="email"
                  type="email"
                  required
                  autoComplete="username"
                />
              </label>
              <label>
                Password
                <input
                  name="password"
                  type="password"
                  minLength={12}
                  required
                  autoComplete={
                    mode === "login" ? "current-password" : "new-password"
                  }
                />
              </label>
              {error && <p role="alert">{error}</p>}
              <button disabled={busy}>
                {mode === "login" ? "Sign in" : "Register"} <ArrowRight />
              </button>
              <button
                className="link"
                type="button"
                onClick={() => {
                  setError("");
                  setMode(mode === "login" ? "register" : "login");
                }}
              >
                {mode === "login" ? "Create an account" : "Return to sign in"}
              </button>
            </form>
          )}
        </div>
        <WorkflowArt />
      </main>
      <footer>
        <Brand />
        <span>Enterprise automation workspace</span>
      </footer>
    </div>
  );
}

const groups = [
  ["Workspace", "Overview", "Invoices", "Approvals", "Exceptions"],
  ["Automation", "Workflow", "Robots", "Jobs", "Queue", "Assistant"],
  ["Finance", "Vendors", "Purchase orders", "ERP ledger", "Reports"],
  [
    "Administration",
    "Audit log",
    "Notifications",
    "Users",
    "Integrations",
    "System health",
    "Admin dashboard",
  ],
];
const icons = [
  LayoutDashboard,
  FileStack,
  ClipboardCheck,
  ShieldCheck,
  GitBranch,
  Radio,
  Activity,
  Layers3,
  Sparkles,
  Boxes,
  FileText,
  CircleDollarSign,
  PanelTop,
  FileText,
  Bell,
  ShieldCheck,
  Settings2,
  Activity,
  ShieldCheck,
];
const when = (val: unknown) =>
  new Date(String(val)).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
const textError = (e: unknown) => (e instanceof Error ? e.message : String(e));
function Tag({ state }: { state: string }) {
  return (
    <span className={"tag " + state.toLowerCase()}>
      <i />
      {state}
    </span>
  );
}
function Grid({ rows, columns }: { rows: RecordRow[]; columns: string[] }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {columns.map((c) => (
                <td key={c}>{String(r[c] ?? "—")}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <div className="empty">No records yet.</div>}
    </div>
  );
}
function Invoices({
  list,
  select,
}: {
  list: Invoice[];
  select: (i: Invoice) => void;
}) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {["Invoice", "Vendor", "Amount", "Status", ""].map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {list.map((i) => (
            <tr key={i.id}>
              <td>
                <button className="link" onClick={() => select(i)}>
                  {i.number || "Unclassified"}
                </button>
              </td>
              <td>{i.vendor || "Unknown"}</td>
              <td>{amount(i.cents, i.currency)}</td>
              <td>
                <Tag state={i.state} />
              </td>
              <td>
                <button
                  className="icon"
                  aria-label={"Inspect " + i.number}
                  onClick={() => select(i)}
                >
                  <ChevronRight size={16} />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!list.length && <div className="empty">No invoices in this view.</div>}
    </div>
  );
}

function App() {
  const [signed, setSigned] = useState(!!sessionStorage.getItem("autoflow")),
    [data, setData] = useState<Workspace | null>(null),
    [page, setPage] = useState("Overview"),
    [selected, setSelected] = useState(""),
    [dialog, setDialog] = useState(""),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false),
    [filter, setFilter] = useState(""),
    [answer, setAnswer] = useState(""),
    [menu, setMenu] = useState(false);
  function exit() {
    sessionStorage.removeItem("autoflow");
    setSigned(false);
    setData(null);
    setSelected("");
    setDialog("");
    setPage("Overview");
    setAnswer("");
    setError("");
  }
  useEffect(() => {
    window.addEventListener("signedout", exit);
    return () => window.removeEventListener("signedout", exit);
  }, []);
  async function refresh() {
    setData(await (await request("workspace")).json());
  }
  useEffect(() => {
    if (!signed) return;
    let active = true;
    const load = async () => {
      try {
        const d = await (await request("workspace")).json();
        if (active) setData(d);
      } catch (e) {
        if (active) setError(textError(e));
      }
    };
    void load();
    const t = setInterval(load, 5000);
    return () => {
      active = false;
      clearInterval(t);
    };
  }, [signed]);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setSelected("");
        setDialog("");
        setMenu(false);
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);
  async function run(fn: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await fn();
      await refresh();
    } catch (e) {
      setError(textError(e));
    } finally {
      setBusy(false);
    }
  }
  function nav(to: string) {
    setPage(to);
    setFilter("");
    setError("");
    setMenu(false);
  }
  if (!signed) return <Entry enter={() => setSigned(true)} />;
  if (!data)
    return (
      <main className="loading">
        <Brand />
        <p>{error || "Loading workspace…"}</p>
        <button onClick={exit}>Return to sign in</button>
      </main>
    );
  const d = data,
    adm = d.user.role === "admin",
    canUpload = adm || d.user.role === "operator",
    canReview = adm || d.user.role === "approver";
  const current = d.invoices.find((i) => i.id === selected);
  const count = (s: string) => d.totals.find((t) => t.state === s)?.count ?? 0;
  const total = d.totals.reduce((a, t) => a + t.count, 0);
  const list = d.invoices.filter(
    (i) =>
      (page !== "Approvals" || i.state === "Review") &&
      (page !== "Exceptions" ||
        i.flags.some(
          (f) => !["High value", "Verify model extraction"].includes(f),
        ) ||
        i.state === "Escalated") &&
      [i.number, i.vendor, i.state, i.po]
        .join(" ")
        .toLowerCase()
        .includes(filter.toLowerCase()),
  );
  const select = (i: Invoice) => {
    setError("");
    setSelected(i.id);
  };
  const hb = d.settings.heartbeat,
    online = hb && Date.now() - Date.parse(hb) < 30000;
  const activity = d.events.map((e) => ({ ...e, at: when(e.at) }));
  const notifications = activity.filter((e) =>
    ["Review requested", "Escalated", "Posted", "Rejected"].includes(
      String((e as RecordRow).action),
    ),
  );
  const indexes = groups.flatMap((g) => g.slice(1));
  const metric = (n: number, label: string, Icon: typeof FileText) => (
    <article className="metric" key={label}>
      <div>
        {label}
        <Icon size={17} />
      </div>
      <strong>{n}</strong>
    </article>
  );
  async function form(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const value = (k: string) => String(f.get(k) || "");
    await run(async () => {
      if (dialog === "Upload") {
        const file = f.get("file") as File;
        const r = await (
          await request(
            "intake?filename=" + encodeURIComponent(file.name),
            "POST",
            file,
          )
        ).json();
        setSelected(r.id);
      }
      if (dialog === "Vendor")
        await request("vendors", "POST", { name: value("name") });
      if (dialog === "Purchase order")
        await request("orders", "POST", {
          po: value("po"),
          vendor: value("vendor"),
          currency: value("currency"),
          cents: Math.round(Number(value("total")) * 100),
        });
      setDialog("");
    });
  }
  return (
    <div className="shell">
      <aside className={menu ? "show" : ""}>
        <Brand />
        <nav>
          {groups.map((g) => (
            <section key={g[0]}>
              <small>{g[0]}</small>
              {g
                .slice(1)
                .filter((n) => !["Users", "Admin dashboard"].includes(n) || adm)
                .map((n) => {
                  const Icon = icons[indexes.indexOf(n)];
                  return (
                    <button
                      key={n}
                      className={page === n ? "active" : ""}
                      onClick={() => nav(n)}
                    >
                      <Icon size={16} />
                      {n}
                      {n === "Approvals" && count("Review") > 0 && (
                        <b>{count("Review")}</b>
                      )}
                    </button>
                  );
                })}
            </section>
          ))}
        </nav>
        <button className="logout" onClick={exit}>
          <LogOut size={16} /> Sign out
        </button>
      </aside>
      <main className="console">
        <header className="top">
          <button
            className="mobile icon"
            aria-label="Toggle navigation"
            onClick={() => setMenu(!menu)}
          >
            <Menu />
          </button>
          <span>
            Workspace <ChevronRight size={13} /> <b>{page}</b>
          </span>
          <button
            className="icon"
            aria-label="Notifications"
            onClick={() => nav("Notifications")}
          >
            <Bell size={19} />
          </button>
          <span className="avatar" title={d.user.email}>
            {d.user.email[0].toUpperCase()}
          </span>
        </header>
        <div className="content">
          <div className="pagehead">
            <div>
              <div className="eyebrow">FINANCE OPERATIONS</div>
              <h1>{page === "Overview" ? "Operations overview" : page}</h1>
            </div>
            {canUpload && (
              <button
                onClick={() => {
                  setError("");
                  setDialog("Upload");
                }}
              >
                <Plus size={17} /> Upload invoice
              </button>
            )}
          </div>
          {error && !dialog && !current && <p role="alert">{error}</p>}
          {page === "Overview" && (
            <>
              <div className="banner">
                <GitBranch />
                <div>
                  <b>Invoice processing</b>
                  <small>
                    {d.robot === "simulation"
                      ? "Simulated robot"
                      : "UiPath Orchestrator"}{" "}
                    · {d.settings.workflow}
                  </small>
                </div>
                <button className="inverse" onClick={() => nav("Workflow")}>
                  View workflow <ArrowUpRight size={15} />
                </button>
              </div>
              <div className="metrics">
                {metric(total, "Invoices received", FileStack)}
                {metric(count("Review"), "Awaiting review", ClipboardCheck)}
                {metric(count("Posted"), "Posted to ERP", CircleDollarSign)}
                {metric(count("Escalated"), "Escalated", Activity)}
              </div>
              <section className="card">
                <div className="cardhead">
                  <h2>Recent invoices</h2>
                  <button className="link" onClick={() => nav("Invoices")}>
                    View all <ArrowRight size={15} />
                  </button>
                </div>
                <Invoices list={d.invoices.slice(0, 6)} select={select} />
              </section>
              <section className="card">
                <div className="cardhead">
                  <h2>Processing activity</h2>
                  <Activity size={18} />
                </div>
                {activity.slice(0, 5).map((e, i) => (
                  <div className="activity" key={i}>
                    <span className="dot" />
                    <b>{(e as RecordRow).action}</b>
                    <small>
                      {(e as RecordRow).actor} · {e.at}
                    </small>
                  </div>
                ))}
                {!activity.length && (
                  <div className="empty">Waiting for activity.</div>
                )}
              </section>
            </>
          )}
          {["Invoices", "Approvals", "Exceptions"].includes(page) && (
            <section className="card">
              <div className="cardhead">
                <h2>
                  {page === "Approvals"
                    ? "Pending decisions"
                    : page === "Exceptions"
                      ? "Flagged transactions"
                      : "Invoice register"}
                </h2>
                <label className="search">
                  <Search size={14} />
                  <input
                    aria-label="Filter invoices"
                    value={filter}
                    placeholder="Filter invoices"
                    onChange={(e) => setFilter(e.target.value)}
                  />
                </label>
              </div>
              <Invoices list={list} select={select} />
            </section>
          )}
          {page === "Workflow" && (
            <section className="card pad">
              <h2>Invoice processing</h2>
              <p>
                Intake → Extract → Match purchase order → Review exceptions →
                Execute robot → Post to ERP
              </p>
              <Tag state={d.settings.workflow} />
              {adm && (
                <button
                  className="spaced"
                  disabled={busy}
                  onClick={() =>
                    run(() =>
                      request(
                        "workflow?state=" +
                          (d.settings.workflow === "running"
                            ? "paused"
                            : "running"),
                        "PUT",
                      ),
                    )
                  }
                >
                  {d.settings.workflow === "running"
                    ? "Pause dispatch"
                    : "Resume dispatch"}
                </button>
              )}
            </section>
          )}
          {["Jobs", "Queue"].includes(page) && (
            <section className="card">
              <Grid
                rows={d.jobs.filter(
                  (j) =>
                    page === "Jobs" ||
                    ["Queued", "Running", "Escalated"].includes(
                      String(j.state),
                    ),
                )}
                columns={["invoice", "state", "attempts", "updated", "detail"]}
              />
            </section>
          )}
          {["Robots", "System health", "Integrations"].includes(page) && (
            <section className="card">
              <Grid
                rows={[
                  { service: "API / database", status: "Connected" },
                  {
                    service: "Queue worker",
                    status: online ? "Online" : "No recent heartbeat",
                  },
                  {
                    service: "Last heartbeat",
                    status: hb ? when(hb) : "Pending",
                  },
                  { service: "Robot adapter", status: d.robot },
                  { service: "AI provider", status: d.ai },
                  { service: "Payment ledger", status: "Simulation" },
                ]}
                columns={["service", "status"]}
              />
              <p className="pad">
                Deployment administrators configure providers through server
                environment settings.
              </p>
            </section>
          )}
          {["Vendors", "Purchase orders"].includes(page) && (
            <section className="card">
              <div className="cardhead">
                <h2>
                  {page === "Vendors" ? "Vendor directory" : "Order register"}
                </h2>
                {adm && (
                  <button
                    onClick={() =>
                      setDialog(
                        page === "Vendors" ? "Vendor" : "Purchase order",
                      )
                    }
                  >
                    <Plus size={15} />
                    Add record
                  </button>
                )}
              </div>
              <Grid
                rows={
                  page === "Vendors"
                    ? d.vendors
                    : d.orders.map((o) => ({
                        ...o,
                        total: amount(Number(o.cents), String(o.currency)),
                      }))
                }
                columns={
                  page === "Vendors" ? ["name"] : ["po", "vendor", "total"]
                }
              />
            </section>
          )}
          {["ERP ledger", "Reports"].includes(page) && (
            <section className="card">
              <div className="cardhead">
                <h2>Simulated payments</h2>
                <button
                  onClick={() =>
                    run(() => download("report", "erp-ledger.csv"))
                  }
                >
                  <ArrowDownToLine size={15} /> Export CSV
                </button>
              </div>
              <Grid
                rows={d.ledger.map((l) => ({
                  ...l,
                  total: amount(Number(l.cents), String(l.currency)),
                }))}
                columns={["invoice", "po", "total", "posted"]}
              />
            </section>
          )}
          {["Audit log", "Notifications"].includes(page) && (
            <section className="card">
              <div className="cardhead">
                <h2>
                  {page === "Audit log" ? "Event history" : "Workflow updates"}
                </h2>
                {page === "Audit log" && (
                  <button
                    onClick={() =>
                      run(() => download("report?kind=events", "events.csv"))
                    }
                  >
                    Export events
                  </button>
                )}
              </div>
              <Grid
                rows={page === "Audit log" ? activity : notifications}
                columns={["at", "action", "actor", "subject", "note"]}
              />
            </section>
          )}
          {page === "Users" && adm && (
            <section className="card">
              {d.users.map((u) => (
                <div className="cardhead" key={u.email}>
                  <b>{u.email}</b>
                  <select
                    aria-label={"Role for " + u.email}
                    disabled={busy || u.email === d.user.email}
                    value={u.role}
                    onChange={(e) =>
                      run(() =>
                        request(
                          "users/" +
                            encodeURIComponent(String(u.email)) +
                            "/role?role=" +
                            e.target.value,
                          "PUT",
                        ),
                      )
                    }
                  >
                    {["viewer", "operator", "approver", "admin"].map((r) => (
                      <option key={r}>{r}</option>
                    ))}
                  </select>
                </div>
              ))}
            </section>
          )}
          {page === "Admin dashboard" && adm && (
            <>
              <div className="metrics">
                {metric(d.users.length, "Accounts", ShieldCheck)}
                {metric(d.vendors.length, "Vendors", Boxes)}
                {metric(d.orders.length, "Purchase orders", FileText)}
                {metric(count("Escalated"), "Escalated jobs", Activity)}
              </div>
              <section className="card">
                <div className="cardhead">
                  <h2>Administration</h2>
                </div>
                {[
                  "Users",
                  "Workflow",
                  "Integrations",
                  "System health",
                  "Audit log",
                ].map((n) => (
                  <div className="cardhead" key={n}>
                    <b>{n}</b>
                    <button className="link" onClick={() => nav(n)}>
                      Open <ArrowRight size={14} />
                    </button>
                  </div>
                ))}
              </section>
            </>
          )}
          {page === "Assistant" && (
            <section className="card pad">
              <Sparkles />
              <h2>Operations assistant</h2>
              <p>Ask about the current workload. Provider: {d.ai}.</p>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const q = new FormData(e.currentTarget).get("q");
                  void run(async () =>
                    setAnswer(
                      (
                        await (
                          await request("assistant", "POST", { question: q })
                        ).json()
                      ).answer,
                    ),
                  );
                }}
              >
                <label>
                  Question
                  <input name="q" minLength={3} maxLength={500} required />
                </label>
                <button disabled={busy}>
                  Ask assistant <ArrowRight size={15} />
                </button>
              </form>
              {answer && <p>{answer}</p>}
            </section>
          )}
        </div>
      </main>
      {(dialog || current) && (
        <div className="overlay">
          <section
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-label={dialog || "Invoice detail"}
          >
            <div className="cardhead">
              <h2>{dialog || current?.number || "Invoice detail"}</h2>
              <button
                className="icon"
                aria-label="Close"
                onClick={() => {
                  setDialog("");
                  setSelected("");
                  setError("");
                }}
              >
                <X />
              </button>
            </div>
            {error && <p role="alert">{error}</p>}
            {dialog ? (
              <form onSubmit={form}>
                {dialog === "Upload" ? (
                  <>
                    <label>
                      Invoice document
                      <input
                        required
                        type="file"
                        name="file"
                        accept=".pdf,.txt,.eml"
                      />
                    </label>
                    <p>
                      Text PDF, labelled TXT or email with one attachment.
                      Maximum 2 MiB.
                    </p>
                  </>
                ) : dialog === "Vendor" ? (
                  <label>
                    Vendor name
                    <input name="name" required />
                  </label>
                ) : (
                  <>
                    <label>
                      Purchase order
                      <input name="po" required />
                    </label>
                    <label>
                      Vendor
                      <select name="vendor">
                        {d.vendors.map((v) => (
                          <option key={v.name}>{v.name}</option>
                        ))}
                      </select>
                    </label>
                    <label>
                      Total
                      <input
                        name="total"
                        type="number"
                        min=".01"
                        step=".01"
                        required
                      />
                    </label>
                    <label>
                      Currency
                      <select name="currency">
                        {["USD", "EUR", "GBP"].map((c) => (
                          <option key={c}>{c}</option>
                        ))}
                      </select>
                    </label>
                  </>
                )}
                <button disabled={busy}>
                  {dialog === "Upload" ? (
                    <Upload size={16} />
                  ) : (
                    <Check size={16} />
                  )}{" "}
                  {dialog === "Upload" ? "Process invoice" : "Save record"}
                </button>
              </form>
            ) : (
              current && (
                <>
                  <Tag state={current.state} />
                  <dl>
                    {Object.entries({
                      Vendor: current.vendor,
                      Date: current.issued,
                      "Purchase order": current.po,
                      Total: amount(current.cents, current.currency),
                      Tax: amount(current.tax, current.currency),
                      Source: current.source,
                      "Submitted by": current.owner,
                    }).map(([k, v]) => (
                      <div key={k}>
                        <dt>{k}</dt>
                        <dd>{v || "Missing"}</dd>
                      </div>
                    ))}
                  </dl>
                  {current.flags.length > 0 && (
                    <p className="flags">{current.flags.join(" · ")}</p>
                  )}
                  {canReview && (
                    <button
                      className="link"
                      onClick={() =>
                        run(() =>
                          download(
                            "invoices/" + current.id + "/document",
                            "invoice-source",
                          ),
                        )
                      }
                    >
                      Download source document
                    </button>
                  )}
                  {canReview && current.state === "Review" && (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        const reason = new FormData(e.currentTarget).get(
                          "reason",
                        );
                        const approve =
                          (
                            (e.nativeEvent as SubmitEvent)
                              .submitter as HTMLButtonElement
                          ).value === "approve";
                        void run(async () => {
                          await request(
                            "invoices/" + current.id + "/decision",
                            "POST",
                            { reason, approve },
                          );
                          setSelected("");
                        });
                      }}
                    >
                      <label>
                        Decision reason
                        <input
                          name="reason"
                          required
                          minLength={4}
                          maxLength={400}
                        />
                      </label>
                      <div className="actions">
                        <button
                          disabled={
                            busy ||
                            current.flags.some(
                              (f) =>
                                ![
                                  "High value",
                                  "Verify model extraction",
                                ].includes(f),
                            ) ||
                            current.owner === d.user.email
                          }
                          value="approve"
                        >
                          Approve
                        </button>
                        <button
                          className="ghost"
                          disabled={busy}
                          value="reject"
                        >
                          Reject
                        </button>
                      </div>
                    </form>
                  )}
                </>
              )
            )}
          </section>
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
