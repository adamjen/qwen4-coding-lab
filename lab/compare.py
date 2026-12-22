"""Equal-weight macro scores and a paired family bootstrap."""
import json
import math
import random
from collections import defaultdict
from statistics import fmean

TRACKS = ("repo", "web", "algo")


def load(path):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            row = json.loads(line)
            for key in ("task", "family", "track", "protocol", "model"):
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f"{path}:{n} missing or invalid {key}")
            if row["track"] not in TRACKS or type(row.get("passed")) is not bool:
                raise ValueError(f"{path}:{n} invalid track or passed value")
            if row["task"] in rows:
                raise ValueError(f"{path}:{n} duplicate attempt")
            rows[row["task"]] = row
    if len({r["model"] for r in rows.values()}) != 1 or len({r["protocol"] for r in rows.values()}) != 1:
        raise ValueError("Expected one model and one protocol per nonempty file")
    return rows


def compare(a, b, draws=10000, seed=42):
    if a.keys() != b.keys():
        raise ValueError("Missing or extra tasks. Include failures and timeouts.")
    if draws < 100:
        raise ValueError("Use at least 100 draws")
    groups = {t: defaultdict(list) for t in TRACKS}
    families = {}
    counts = {t: [0, 0, 0] for t in TRACKS}
    wins = losses = 0
    for key in sorted(a):
        left, right = a[key], b[key]
        if any(left[k] != right[k] for k in ("family", "track", "protocol")):
            raise ValueError(f"Unmatched protocol or task metadata for {key}")
        track, fam = left["track"], left["family"]
        if families.setdefault(fam, track) != track:
            raise ValueError("Family spans tracks. Use a joint sampling design.")
        x, y = left["passed"], right["passed"]
        groups[track][fam].append(y - x)
        wins += y > x
        losses += x > y
        c = counts[track]
        c[0] += x
        c[1] += y
        c[2] += 1
    if any(not g for g in groups.values()):
        raise ValueError("Need at least one task per track")
    scores = {t: {"base_pct": 100*x/n, "candidate_pct": 100*y/n,
                  "tasks": n, "families": len(groups[t])}
              for t, (x, y, n) in counts.items()}
    base = fmean(s["base_pct"] for s in scores.values())
    cand = fmean(s["candidate_pct"] for s in scores.values())
    out = {"tracks": scores, "base_pct": base, "candidate_pct": cand,
           "delta_points": cand - base, "wins": wins, "losses": losses,
           "ties": len(a) - wins - losses}
    if min(map(len, groups.values())) < 2:
        out["warning"] = "Too few families for a paired interval"
        return out
    rng = random.Random(seed)
    strata = [[(sum(d), len(d)) for d in g.values()] for g in groups.values()]

    def sample(pairs):
        total = n = 0
        for delta, size in rng.choices(pairs, k=len(pairs)):
            total += delta
            n += size
        return total/n

    dist = sorted(100 * fmean(sample(p) for p in strata) for _ in range(draws))
    out["paired_95pct_delta_points"] = [dist[math.ceil(p * draws)-1] for p in (.025, .975)]
    out["draws"] = draws
    out["seed"] = seed
    if min(map(len, groups.values())) < 20:
        out["warning"] = "Few families. Interval is exploratory."
    return out
