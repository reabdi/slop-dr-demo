import assert from "node:assert/strict";
import { test } from "node:test";

import { daysLeft, label, useSoon, type Item } from "../src/expiry.ts";

const today = new Date(2027, 0, 10); // 10 January 2027, local time

const item = (id: number, expires: string | null): Item => ({ id, name: `item ${id}`, quantity: 1, expires });

test("daysLeft counts whole days", () => {
  assert.equal(daysLeft("2027-01-10", today), 0);
  assert.equal(daysLeft("2027-01-13", today), 3);
  assert.equal(daysLeft("2027-01-08", today), -2);
});

test("label reads naturally", () => {
  assert.equal(label(item(1, null), today), "keeps");
  assert.equal(label(item(1, "2027-01-10"), today), "expires today");
  assert.equal(label(item(1, "2027-01-11"), today), "1 day left");
  assert.equal(label(item(1, "2027-01-07"), today), "expired 3 days ago");
});

test("useSoon keeps items due within the window, soonest first", () => {
  const list = [item(1, "2027-02-01"), item(2, "2027-01-12"), item(3, null), item(4, "2027-01-09")];
  assert.deepEqual(useSoon(list, today).map((i) => i.id), [4, 2]);
});
