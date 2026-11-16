// EP32 — the FIRST build (prompt one, the casual ask), kept as the bug it is. NOT the tool.
// Its real sins on the fixture, every one verified by test/wrongbuilds.mjs:
//   1. new Date() parsing — accepts 03/14/2027, silently rolls 2027-06-31 to July 1.
//   2. No renewal handling — four superseded cards count as expired (7 "dead", truth is 3).
//   3. The "— TRUCKS —" section divider becomes a credential with an Invalid Date, and
//      NaN comparisons wave it through as fine.
//   4. The exact-duplicate forklift row is counted twice on the renew-now list.
(function (root) {
  "use strict";
  function audit(csv, asOfISO) {
    const now = asOfISO ? new Date(asOfISO) : new Date();
    const lines = csv.split("\n").slice(1).filter(l => l.trim());
    const expired = [], soon = [], fine = [];
    for (const line of lines) {
      const parts = line.split(",");
      const holder = (parts[0] || "").trim();
      const cred = (parts[1] || "").trim();
      const exp = new Date((parts[2] || "").trim());
      const days = (exp - now) / 86400000;
      const rec = { holder, credential: cred, days: Math.round(days) };
      if (exp < now) expired.push(rec);
      else if (days <= 30) soon.push(rec);
      else fine.push(rec);
    }
    const verdict = expired.length + " credentials are EXPIRED and " + soon.length +
      " expire within 30 days. Act on these first!";
    if (expired.length !== 7 || soon.length !== 4)
      console.error("EP32 DEMO GUARD: v1 stopped failing the way the episode shows (expired=" +
        expired.length + " soon=" + soon.length + ")");
    return { expired, soon, okCount: fine.length, verdict };
  }
  root.LC_V1 = { audit };
})(typeof window !== "undefined" ? window : (typeof module !== "undefined" ? module.exports : this));
