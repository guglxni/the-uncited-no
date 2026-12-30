"""The numbers. Each formula is worked through in docs/math/."""

from __future__ import annotations

import math
from collections import Counter

import numpy as np

Z = 1.959963984540054


def wilson(x: int, n: float, z: float = Z) -> tuple[float, float]:
    """95% range for a share x/n. n may be an effective sample size."""
    if n <= 0:
        return 0.0, 1.0
    p = min(max(x / n, 0.0), 1.0)
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def within(groups: list[list[int]]) -> float:
    """How alike claims from one report are (the ANOVA estimate of the ICC), at least 0."""
    groups = [g for g in groups if g]
    k, n = len(groups), sum(map(len, groups))
    if k < 2 or n <= k:
        return 0.0
    grand = sum(map(sum, groups)) / n
    between = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups) / (k - 1)
    inside = sum(sum((v - sum(g) / len(g)) ** 2 for v in g) for g in groups) / (n - k)
    m0 = (n - sum(len(g) ** 2 for g in groups) / n) / (k - 1)
    bottom = between + (m0 - 1) * inside
    return max(0.0, (between - inside) / bottom) if bottom > 0 else 0.0


def clustered(groups: list[list[int]]) -> dict:
    """A share with a range that allows for claims coming in reports.

    Effective size = n / (1 + (m - 1) * icc), with m the claim-weighted mean
    group size, then Wilson on that size.
    """
    groups = [g for g in groups if g]
    x, n = sum(map(sum, groups)), sum(map(len, groups))
    if n == 0:
        return {"x": 0, "n": 0, "share": None, "low": None, "high": None, "reports": 0}
    icc = within(groups)
    m = sum(len(g) ** 2 for g in groups) / n
    effect = 1 + (m - 1) * icc
    size = n / effect
    low, high = wilson(x / effect, size)
    return {"x": x, "n": n, "share": x / n, "low": low, "high": high, "reports": len(groups),
            "icc": icc, "design_effect": effect, "effective_n": size}


def bootstrap(groups: list[list[int]], times: int = 10_000, seed: int = 20270101) -> tuple[float, float]:
    """A second opinion on the range: resample whole reports."""
    groups = [g for g in groups if g]
    if not groups:
        return 0.0, 1.0
    x, n = np.array([sum(g) for g in groups]), np.array([len(g) for g in groups])
    pick = np.random.default_rng(seed).integers(0, len(groups), (times, len(groups)))
    shares = x[pick].sum(1) / n[pick].sum(1)
    low, high = np.percentile(shares, [2.5, 97.5])
    return float(low), float(high)


def none_seen(n: float) -> float:
    """If 0 of n went wrong, the true rate is below this, at 95% (exact; about 3/n)."""
    return 1 - 0.05 ** (1 / n) if n > 0 else 1.0


def direction(invented: int, missed: int, wrong: int) -> float:
    """Direction index: above 0 invents, below 0 misses. From LegalHalluLens, 4.2."""
    return (invented - missed) / wrong if wrong else 0.0


def closure(present_said_absent: int, present: int, absent_said_present: int, absent: int) -> dict:
    """Two error rates kept apart, for the test of AI tools.

    Over-closing is saying "not present" about a term that is there.
    """
    over = present_said_absent / present if present else 0.0
    under = absent_said_present / absent if absent else 0.0
    return {"over": over, "under": under, "balanced": 1 - (over + under) / 2}


def kappa(first: list[str], second: list[str]) -> dict:
    """Agreement between two rounds of marking, beyond chance (Cohen 1960)."""
    n = len(first)
    if n == 0 or n != len(second):
        raise ValueError("both rounds need the same claims")
    agree = sum(a == b for a, b in zip(first, second)) / n
    c1, c2 = Counter(first), Counter(second)
    chance = sum(c1[k] * c2[k] for k in c1) / (n * n)
    return {"n": n, "agree": agree, "chance": chance, "kappa": 1.0 if chance == 1 else (agree - chance) / (1 - chance)}


def tally(marks: list[dict], reports: list[str] | None = None) -> dict:
    """Every number the paper may use, from the marking sheet alone."""
    counted = [m for m in marks if m["verdict"] in ("true", "false", "unclear")]
    seen, twice = set(), []
    for m in counted:
        key = (m["task"], m["term"].strip().lower())
        if key in seen:
            twice.append(f"{m['task']}: {m['term']}")
        seen.add(key)
    if twice:
        raise ValueError("a term counts once per report, but these appear twice: " + "; ".join(twice))
    for m in counted:
        if not m["term"].strip():
            raise ValueError(f"claim {m['id']} has a verdict but no term")
        if m["verdict"] == "false" and (m["kind"] not in ("throughout", "contradicts") or not m["line"].strip()):
            raise ValueError(f"claim {m['id']} is false, so it needs a kind and the line that proves it")
    names = reports or sorted({m["task"] for m in marks})
    by = {r: [m for m in counted if m["task"] == r] for r in names}

    def share(test) -> dict:
        return clustered([[int(test(m)) for m in by[r]] for r in names])

    def throughout(m: dict) -> bool:
        return m["verdict"] == "false" and m["kind"] == "throughout"

    def contradicts(m: dict) -> bool:
        return m["verdict"] == "false" and m["kind"] == "contradicts"

    hit = sum(any(map(throughout, by[r])) for r in names)
    low, high = wilson(hit, len(names))
    false = [m for m in counted if m["verdict"] == "false"]
    head = share(throughout)
    return {
        "reports": len(names),
        "reports_with_no_claims": sum(not by[r] for r in names),
        "claims": len(counted),
        "set_aside": len(marks) - len(counted),
        "wrong_throughout": head,
        "wrong_throughout_bootstrap": bootstrap([[int(throughout(m)) for m in by[r]] for r in names]),
        "contradicts_itself": share(contradicts),
        "true": sum(m["verdict"] == "true" for m in counted),
        "unclear": sum(m["verdict"] == "unclear" for m in counted),
        "reports_hit": {"x": hit, "n": len(names), "share": hit / len(names) if names else None, "low": low, "high": high},
        "if_none": none_seen(head.get("effective_n") or 0) if head["x"] == 0 and head["n"] else None,
        "material": sum(m.get("weight") == "material" for m in false if m["kind"] == "throughout"),
        "origin": dict(Counter(m.get("origin") or "unknown" for m in false)),
        "notes_had_it": sum(m.get("notes_had_it") == "yes" for m in false),
        "false": len(false),
    }
