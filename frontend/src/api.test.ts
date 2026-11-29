import { expect, it } from "vitest";
import { amount } from "./api";
it("formats minor units and marks invalid amounts", () => {
  expect(amount(248000, "USD")).toBe("$2,480.00");
  expect(amount(-1, "USD")).toBe("Unverified");
  expect(amount(0, "?")).toBe("Unverified");
});
