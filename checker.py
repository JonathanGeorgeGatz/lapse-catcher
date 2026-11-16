#!/usr/bin/env python3
"""EP32 independent checker — a second implementation of the Lapse Catcher SPEC in Python,
written against the spec (not the JS). audit(csv_text, settings) -> report dict whose
flattened fields must equal the JS engine's exactly."""
import csv as _csv
import io

DEF = {"asOfISO": "2026-11-16", "redDays": 30, "amberDays": 60, "graceDays": 0}

def half_up_div(a, b):
    return (2 * a + b) // (2 * b)

def s_half_up_div(a, b):
    return (-1 if a < 0 else 1) * half_up_div(abs(a), b)

def parse_date(s):
    s = (s or "").strip()
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return None
    y_s, m_s, d_s = s[0:4], s[5:7], s[8:10]
    if not (y_s.isdigit() and m_s.isdigit() and d_s.isdigit()):
        return None
    y, m, d = int(y_s), int(m_s), int(d_s)
    if m < 1 or m > 12 or d < 1:
        return None
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    if d > [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]:
        return None
    return (y, m, d)

def epoch_day(dt):
    y, m, d = dt
    y -= 1 if m <= 2 else 0
    era = y // 400 if y >= 0 else (y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468

def iso_of(dt):
    return "%04d-%02d-%02d" % dt

def key_of(s):
    return " ".join(s.strip().lower().split())

def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)

def audit(text, settings=None):
    S = dict(DEF)
    S.update(settings or {})
    as_of = parse_date(S["asOfISO"])
    if as_of is None:
        raise ValueError("as-of date unreadable — write it YYYY-MM-DD")
    if not all(_is_int(S[k]) for k in ("redDays", "amberDays", "graceDays")) \
            or S["redDays"] < 0 or S["graceDays"] < 0:
        raise ValueError("settings must be whole numbers")
    if S["amberDays"] <= S["redDays"]:
        raise ValueError("the watch window must be longer than the renew-now window")
    as_of_day = epoch_day(as_of)

    raw = [r for r in _csv.reader(io.StringIO(text))
           if len(r) > 1 or (r and r[0].strip() != "")]
    if not raw:
        raise ValueError("Paste your roster (or load the sample).")
    head = [c.strip().lower() for c in raw[0]]
    for n in ("holder", "credential", "expires"):
        if n not in head:
            raise ValueError("The paste is missing a “%s” column." % n)
    ih, ic, ie = head.index("holder"), head.index("credential"), head.index("expires")

    refused, kept, seen = [], [], set()
    rows_in = 0
    for r in range(1, len(raw)):
        rows_in += 1
        row = raw[r]
        line = r + 1
        get = lambda i: (row[i] if i < len(row) else "").strip()
        who, what, raw_exp = get(ih), get(ic), get(ie)
        rec = {"line": line, "who": who or "(blank)", "what": what or "(blank)"}
        if not who:
            refused.append({**rec, "reason": "holder missing"}); continue
        if not what:
            refused.append({**rec, "reason": "credential missing"}); continue
        dt = parse_date(raw_exp)
        if dt is None:
            refused.append({**rec, "reason": "expiry unreadable — write it YYYY-MM-DD"}); continue
        exp = iso_of(dt)
        dup = key_of(who) + "|" + key_of(what) + "|" + exp
        if dup in seen:
            refused.append({**rec, "reason": "duplicate row — the first one was kept"}); continue
        seen.add(dup)
        kept.append({"holder": who, "credential": what, "hk": key_of(who), "ck": key_of(what),
                     "expires": exp, "day": epoch_day(dt)})

    latest = {}
    for k in kept:
        gk = k["hk"] + "|" + k["ck"]
        if gk not in latest or k["expires"] > latest[gk]["expires"]:
            latest[gk] = k
    items, superseded = [], []
    for k in kept:
        cur = latest[k["hk"] + "|" + k["ck"]]
        if k is cur:
            dl = k["day"] - as_of_day
            if dl < -S["graceDays"]:
                st = "LAPSED"
            elif dl < 0:
                st = "GRACE"
            elif dl <= S["redDays"]:
                st = "RED"
            elif dl <= S["amberDays"]:
                st = "AMBER"
            else:
                st = "OK"
            items.append({"holder": k["holder"], "credential": k["credential"],
                          "expires": k["expires"], "daysLeft": dl, "status": st,
                          "hk": k["hk"], "ck": k["ck"]})
        else:
            superseded.append({"holder": k["holder"], "credential": k["credential"],
                               "expires": k["expires"], "by": cur["expires"],
                               "hk": k["hk"], "ck": k["ck"]})
    items.sort(key=lambda it: (it["daysLeft"], it["hk"], it["ck"]))
    superseded.sort(key=lambda s: (s["hk"], s["ck"], s["expires"]))

    counts = {"rowsIn": rows_in, "kept": len(items), "superseded": len(superseded),
              "refused": len(refused), "lapsed": 0, "grace": 0, "red": 0, "amber": 0, "ok": 0}
    for it in items:
        counts[{"LAPSED": "lapsed", "GRACE": "grace", "RED": "red",
                "AMBER": "amber", "OK": "ok"}[it["status"]]] += 1

    exposure = 0
    by_holder = {}
    for it in items:
        e = -it["daysLeft"] if it["daysLeft"] < 0 else 0
        exposure += e
        by_holder[it["hk"]] = by_holder.get(it["hk"], 0) + e
    exposure_by_holder = sum(by_holder.values())

    calendar90 = sum(1 for it in items if 0 <= it["daysLeft"] <= 90)
    worst = None
    if items and items[0]["daysLeft"] < 0:
        w = items[0]
        worst = {"holder": w["holder"], "credential": w["credential"],
                 "expires": w["expires"], "daysLeft": w["daysLeft"]}

    rows_tie = counts["rowsIn"] == counts["kept"] + counts["superseded"] + counts["refused"]
    counts_tie = counts["lapsed"] + counts["grace"] + counts["red"] + counts["amber"] + counts["ok"] == counts["kept"]
    exposure_tie = exposure == exposure_by_holder
    share = s_half_up_div(len(refused) * 1000, rows_in) if rows_in else 0
    trusted = rows_tie and counts_tie and exposure_tie and share <= 300
    banner = ""
    if not trusted:
        if not rows_tie:
            why = "the row buckets do not tie."
        elif not counts_tie:
            why = "the status counts do not tie."
        elif not exposure_tie:
            why = "the exposure totals do not tie."
        else:
            why = "too many rows refused (%.1f%% — more than 30%%). Fix the paste and run it again." % (share / 10)
        banner = "DO NOT TRUST THIS AUDIT — " + why
    return {"settings": {"asOfISO": S["asOfISO"], "redDays": S["redDays"],
                         "amberDays": S["amberDays"], "graceDays": S["graceDays"]},
            "counts": counts,
            "items": [{"holder": it["holder"], "credential": it["credential"],
                       "expires": it["expires"], "daysLeft": it["daysLeft"],
                       "status": it["status"]} for it in items],
            "superseded": [{"holder": s["holder"], "credential": s["credential"],
                            "expires": s["expires"], "by": s["by"]} for s in superseded],
            "refused": refused, "exposureDays": exposure, "calendar90": calendar90,
            "worst": worst,
            "recon": {"rowsTie": rows_tie, "countsTie": counts_tie, "exposureTie": exposure_tie,
                      "refusedShare_tenths": share, "trusted": trusted, "banner": banner}}

if __name__ == "__main__":
    import json, sys
    print(json.dumps(audit(open(sys.argv[1]).read(),
                           json.loads(sys.argv[2]) if len(sys.argv) > 2 else None), indent=1))
