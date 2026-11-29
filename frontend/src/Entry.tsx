import React, { useState } from "react";
import {
  Layers3,
  GitBranch,
  FileText,
  ShieldCheck,
  ChevronRight,
  ArrowUpRight,
  ArrowRight,
} from "lucide-react";
import { request } from "./api";
export function Brand() {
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
export function Entry({ enter }: { enter: () => void }) {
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
