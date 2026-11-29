import { test, expect } from "@playwright/test";
import path from "node:path";
test("operator uploads an invoice and verifies the simulated ERP posting", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Open workspace" }).click();
  await page.getByLabel("Email address").fill("operator@example.invalid");
  await page
    .getByLabel("Password", { exact: true })
    .fill(process.env.E2E_PASSWORD!);
  await page
    .getByRole("button", { name: "Sign in", exact: true })
    .last()
    .click();
  await expect(
    page.getByRole("heading", { name: "Operations overview" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Upload invoice" }).click();
  await page
    .getByLabel("Invoice document")
    .setInputFiles(path.resolve("../sample-data/northstar.txt"));
  await page.getByRole("button", { name: "Process invoice" }).click();
  const detail = page.getByRole("dialog");
  await expect(detail.getByRole("heading", { name: "NS-1041" })).toBeVisible();
  await expect(detail.getByText("Posted", { exact: true })).toBeVisible({
    timeout: 20000,
  });
  await detail.getByRole("button", { name: "Close" }).click();
  await page.getByRole("button", { name: "ERP ledger", exact: true }).click();
  await expect(page.getByRole("cell", { name: "$2,480.00" })).toBeVisible();
});

test("an independent reviewer releases a high-value invoice", async ({
  page,
  request,
}) => {
  const login = await request.post("/api/auth/login", {
    data: {
      email: "operator@example.invalid",
      password: process.env.E2E_PASSWORD,
    },
  });
  const { token } = await login.json();
  const { readFile } = await import("node:fs/promises");
  const upload = await request.post("/api/intake?filename=forma.txt", {
    headers: { Authorization: "Bearer " + token },
    data: await readFile("../sample-data/forma.txt"),
  });
  expect(upload.ok()).toBeTruthy();
  await page.goto("/");
  await page.getByRole("button", { name: "Open workspace" }).click();
  await page.getByLabel("Email address").fill("reviewer@example.invalid");
  await page
    .getByLabel("Password", { exact: true })
    .fill(process.env.E2E_PASSWORD!);
  await page
    .getByRole("button", { name: "Sign in", exact: true })
    .last()
    .click();
  await page.getByRole("button", { name: /^Approvals/ }).click();
  await page.getByRole("button", { name: "FS-2091", exact: true }).click();
  await page
    .getByLabel("Decision reason")
    .fill("Confirmed invoice and purchase order");
  await page.getByRole("button", { name: "Approve", exact: true }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await page.getByRole("button", { name: "ERP ledger", exact: true }).click();
  await expect(page.getByRole("cell", { name: "$14,800.00" })).toBeVisible({
    timeout: 20000,
  });
});
