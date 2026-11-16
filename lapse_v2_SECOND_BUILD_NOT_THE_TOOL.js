// EP32 — the SECOND build: an independent rebuild from the written rules, kept as the bug it
// is. NOT the tool. Four quiet habits, each one a real split against the final rules on the
// fixture (verified by test/wrongbuilds.mjs):
//   1. RENEW NOW uses strictly-less-than, so the CDL sitting exactly AT 30 days reads AMBER.
//   2. Renewals keep the FIRST row seen per (holder, credential), not the latest expiry —
//      the renewed medical card reads LAPSED off its dead predecessor.
//   3. A hand-rolled 28-day February — the forklift card expiring 2028-02-29 is refused as
//      unreadable, though leap day is a real date.
//   4. daysLeft <= 0 counts as dead — "lapses today" is called LAPSED while the card is
//      still valid through the day.
(function (root) {
  "use strict";
  const DEF = { asOfISO: "2026-11-16", redDays: 30, amberDays: 60, graceDays: 0 };
  const LEN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];   // habit 3: flat February
  function parse(s) {
    const m = /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/.exec((s || "").trim());
    if (!m) return null;
    const y = +m[1], mo = +m[2], d = +m[3];
    if (mo < 1 || mo > 12 || d < 1 || d > LEN[mo - 1]) return null;
    return { y, m: mo, d };
  }
  function days(dt) {
    let y = dt.y - (dt.m <= 2 ? 1 : 0);
    const era = Math.floor(y / 400), yoe = y - era * 400;
    const doy = Math.floor((153 * (dt.m + (dt.m > 2 ? -3 : 9)) + 2) / 5) + dt.d - 1;
    return era * 146097 + yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy - 719468;
  }
  const key = s => s.trim().toLowerCase().replace(/\s+/g, " ");
  function audit(csv, settings) {
    const S = Object.assign({}, DEF, settings || {});
    const asOf = parse(S.asOfISO);
    if (!asOf) throw new Error("bad as-of date");
    const asOfDay = days(asOf);
    const lines = csv.replace(/\r/g, "").split("\n").filter(l => l.trim());
    const refused = [], current = new Map();          // habit 2: first row seen wins
    let rowsIn = 0;
    for (let i = 1; i < lines.length; i++) {
      rowsIn++;
      const p = lines[i].split(",");
      const who = (p[0] || "").trim(), what = (p[1] || "").trim();
      if (!who) { refused.push({ line: i + 1, reason: "holder missing" }); continue; }
      if (!what) { refused.push({ line: i + 1, reason: "credential missing" }); continue; }
      const dt = parse(p[2]);
      if (!dt) { refused.push({ line: i + 1, reason: "expiry unreadable — write it YYYY-MM-DD" }); continue; }
      const gk = key(who) + "|" + key(what);
      if (current.has(gk)) { continue; }              // later rows silently ignored
      current.set(gk, { holder: who, credential: what, daysLeft: days(dt) - asOfDay });
    }
    const items = [...current.values()].sort((a, b) => a.daysLeft - b.daysLeft);
    const counts = { lapsed: 0, grace: 0, red: 0, amber: 0, ok: 0 };
    let exposure = 0;
    for (const it of items) {
      const dl = it.daysLeft;
      if (dl <= 0) {                                   // habit 4: today counts as dead
        it.status = dl >= -S.graceDays && dl < 0 ? "GRACE" : "LAPSED";
        if (it.status === "LAPSED") { counts.lapsed++; exposure += -dl; }
        else counts.grace++;
      } else if (dl < S.redDays) { it.status = "RED"; counts.red++; }   // habit 1: strict <
      else if (dl < S.amberDays) { it.status = "AMBER"; counts.amber++; }
      else { it.status = "OK"; counts.ok++; }
    }
    return { rowsIn, kept: items.length, refusedCount: refused.length, refused,
      counts, exposureDays: exposure, items };
  }
  root.LC_V2 = { audit };
})(typeof window !== "undefined" ? window : (typeof module !== "undefined" ? module.exports : this));
