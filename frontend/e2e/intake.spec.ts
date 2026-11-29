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
