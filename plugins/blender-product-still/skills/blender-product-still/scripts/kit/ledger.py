"""The builder's own scoreboard: every version measured the same way, beside the one before and the best so far. Plain python, no Blender.

    T = Table("out/checks.json")
    T.want("wrist bend, degrees", most=65)            # a limit, with where it comes from
    T.want("head speed, typical", near=.48, give=.5, why="tracked footage")
    T.planted("wrist bend, degrees", measure, good=pose_a, broken=pose_with_a_bent_hand)
    T.add("v12", {"wrist bend, degrees": 56, "head speed, typical": .9})   # prints the table, returns what fails and what got worse
"""
import json, os


class Table:
    def __init__(s, path):
        s.path = path; d = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
        s.wants, s.rows = d.get("wants", {}), d.get("rows", [])

    def _save(s):
        json.dump(dict(wants=s.wants, rows=s.rows), open(s.path, "w", encoding="utf-8"), indent=1)

    def want(s, name, most=None, least=None, near=None, give=0., why=""):
        """What a good one measures. most / least: limits. near, give: the real thing's value and how far off is still right. why: footage, a photo, a drawing, the user's own words; '' = a guess, and the table says so."""
        if most is None and least is None and near is None: raise ValueError(f"{name}: a measure without a limit cannot fail")
        old = s.wants.get(name, {}); s.wants[name] = dict(most=most, least=least, near=near, give=give, why=why, planted=old.get("planted", False)); s._save()

    def off(s, name, v):
        """How far outside its limits a value is; 0 = right."""
        w = s.wants[name]; o = 0.
        if v != v: return float("inf")                              # not a number: never right
        if w["most"] is not None: o = max(o, v - w["most"])
        if w["least"] is not None: o = max(o, w["least"] - v)
        if w["near"] is not None: o = max(o, abs(v - w["near"]) - w["give"])
        return o

    def planted(s, name, measure, good, broken):
        """Proves that a measure can fail: it has to pass the good one and fail one that you broke on purpose."""
        a, b = s.off(name, measure(good)), s.off(name, measure(broken))
        if a > 0: raise AssertionError(f"{name}: fails the good one too (off by {a:.3g})")
        if b <= 0: raise AssertionError(f"{name}: passes a broken one, so it says nothing")
        s.wants[name]["planted"] = True; s._save()

    def add(s, version, values, note="", say=True):
        """Measures of one version, ALL of them each time. Returns (fails, worse): names outside their limits, and names further off than in the version before."""
        lost = [n for n in s.wants if n not in values]; new = [n for n in values if n not in s.wants]
        if new: raise KeyError(f"no limit was set for {new}: say first what a good one measures")
        off = {n: s.off(n, float(v)) for n, v in values.items()}; last = s.rows[-1] if s.rows else None
        best = min(s.rows, key=lambda r: (len(r["fails"]), sum(r["share"].values()))) if s.rows else None
        size = lambda n: max(abs(s.wants[n][k]) for k in ("most", "least", "near") if s.wants[n][k] is not None) or 1.
        fails = [n for n in off if off[n] > 0] + [n + " (not measured)" for n in lost]
        worse = [n for n in off if last and n in last["values"] and off[n] > s.off(n, last["values"][n]) + 1e-9]
        s.rows.append(dict(version=version, values={n: float(v) for n, v in values.items()}, share={n: min(o/size(n), 9.) for n, o in off.items()}, fails=fails, worse=worse, note=note)); s._save()
        if say:
            f = lambda r, n: f"{r['values'][n]:9.3g}" if r and n in r["values"] else "        -"
            print(f"{'':34s}{(last or {}).get('version', '-'):>9s}{(best or {}).get('version', '-') + '*':>10s}{version:>9s}   wanted   (* = best so far)")
            for n in values:
                w = s.wants[n]; want = " ".join(t for t in (f"under {w['most']:g}" if w["most"] is not None else "", f"over {w['least']:g}" if w["least"] is not None else "", f"{w['near']:g} +- {w['give']:g}" if w["near"] is not None else "") if t)
                print(f"{n[:33]:34s}{f(last, n)} {f(best, n)}{values[n]:9.3g}   {want}" + ("  FAIL" if off[n] > 0 else "") + ("  worse than before" if n in worse else "") + ("" if w["why"] else "  (limit is a guess)") + ("" if w["planted"] else "  (never seen to fail)"))
            for n in lost: print(f"{n[:33]:34s} NOT MEASURED this time")
        return fails, worse
