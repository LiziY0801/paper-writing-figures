"""Summarize complete, paired binary first-attempt outcomes using only Python's stdlib."""

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from math import floor


def read_pairs(stream):
    rows = csv.reader(stream, strict=True)
    header = [v.strip() for v in next(rows, [])]
    required = {"unit", "seed", "baseline", "method"}
    if len(header) != len(set(header)) or set(header) not in (required, required | {"stratum"}):
        raise ValueError("Expected unique columns unit,seed,baseline,method and optional stratum.")
    pairs, strata = defaultdict(dict), {}
    for values in rows:
        if len(values) != len(header) or any(not v.strip() for v in values):
            raise ValueError(f"Line {rows.line_num}: blank field or incorrect column count.")
        row = dict(zip(header, (v.strip() for v in values)))
        unit, seed, group = row["unit"], row["seed"], row.get("stratum", "")
        if seed in pairs[unit]:
            raise ValueError(f"Line {rows.line_num}: duplicate unit and seed.")
        if strata.setdefault(unit, group) != group:
            raise ValueError(f"Line {rows.line_num}: conflicting strata for one unit.")
        if any(row[k] not in {"0", "1"} for k in ("baseline", "method")):
            raise ValueError(f"Line {rows.line_num}: outcomes must be 0 or 1.")
        pairs[unit][seed] = row["baseline"] + row["method"]
    if not pairs:
        raise ValueError("No paired outcomes.")
    seed_keys = next(iter(pairs.values())).keys()
    if any(by_seed.keys() != seed_keys for by_seed in pairs.values()):
        raise ValueError("Incomplete pairing: each unit must have the same set of seeds.")
    return pairs, strata


def percentile(sorted_values, q):
    """Linear interpolation at (n - 1) * q."""
    pos = (len(sorted_values) - 1) * q
    i = floor(pos)
    j = min(i + 1, len(sorted_values) - 1)
    return sorted_values[i] + (sorted_values[j] - sorted_values[i]) * (pos - i)


def summarize(stream, resamples=10000, rng_seed=0):
    if resamples < 2:
        raise ValueError("Use at least two bootstrap resamples.")
    pairs, strata = read_pairs(stream)
    n = len(pairs)
    seeds = len(next(iter(pairs.values())))
    total = n * seeds
    counts = Counter()
    grouped = defaultdict(list)
    for unit in sorted(pairs):
        outcomes = Counter(pairs[unit].values())
        counts.update(outcomes)
        # Integer numerator of the unit mean. Divide by the common seed count only once.
        grouped[strata[unit]].append(outcomes["01"] - outcomes["10"])
    groups = [grouped[g] for g in sorted(grouped)]
    rng = random.Random(rng_seed)
    draws = sorted(
        sum(sum(rng.choices(g, k=len(g))) for g in groups)
        for _ in range(resamples)
    )
    keys = {"11": "both_succeed", "00": "both_fail", "01": "recovered", "10": "lost"}
    return {
        "units": n,
        "seeds_per_unit": seeds,
        "unit_seed_pairs": total,
        "strata": len(groups),
        "outcome_counts": {name: counts[k] for k, name in keys.items()},
        "mean_counts_per_seed": {name: counts[k] / seeds for k, name in keys.items()},
        "first_attempt_success_pct": {
            "baseline": 100 * (counts["11"] + counts["10"]) / total,
            "method": 100 * (counts["11"] + counts["01"]) / total,
        },
        "method_minus_baseline_pp": 100 * (counts["01"] - counts["10"]) / total,
        "bootstrap": {
            "estimand": "method_minus_baseline_pp",
            "type": "paired stratified unit bootstrap, percentile, fixed observed seeds",
            "confidence_level": 0.95,
            "ci_pp": [100 * percentile(draws, q) / total for q in (0.025, 0.975)],
            "resamples": resamples,
            "rng_seed": rng_seed,
            "singleton_strata": sum(len(g) == 1 for g in groups),
            "constant_draws": draws[0] == draws[-1],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", help="UTF-8 CSV of matched first attempts")
    parser.add_argument("--resamples", type=int, default=10000)
    parser.add_argument("--rng-seed", type=int, default=0, help="Bootstrap RNG seed")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            result = summarize(stream, args.resamples, args.rng_seed)
    except (OSError, UnicodeError, csv.Error):
        result = {"error": "Unable to read a well-formed UTF-8 CSV."}
    except ValueError as exc:
        result = {"error": str(exc)}
    print(json.dumps(result, indent=2, allow_nan=False))
    return 2 if "error" in result else 0


if __name__ == "__main__":
    raise SystemExit(main())
