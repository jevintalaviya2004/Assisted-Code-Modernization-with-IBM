# analyze.py
# Key finding: km_since_service and load_factor are the strongest predictors of breakdown.
# Total odometer and age look obvious but do NOT separate the two groups — cars break down
# regardless of overall mileage or how old they are; what matters is how overdue they are
# for their NEXT service and how hard they are driven (load_factor).

import pandas as pd


def compare_groups(df: pd.DataFrame) -> None:
    """Print per-column mean for broke-down vs. did-not-break-down cars."""
    numeric_cols = [c for c in df.columns if c not in ("car_id", "broke_down")]
    broke = df[df["broke_down"] == 1]
    ok    = df[df["broke_down"] == 0]
    print(f"\n{'Column':<22} {'Broke down':>12} {'Did not':>12} {'Diff':>10}")
    print("-" * 60)
    for col in numeric_cols:
        b_mean = broke[col].mean()
        o_mean = ok[col].mean()
        diff   = b_mean - o_mean
        print(f"{col:<22} {b_mean:>12.2f} {o_mean:>12.2f} {diff:>+10.2f}")


def build_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute a 0-100 risk score from the two separating factors:
      - km_since_service  (higher = more overdue)
      - load_factor       (higher = harder driven)
    Each factor is min-max normalised to [0, 1], then averaged and scaled to 100.
    """
    df = df.copy()
    for col in ("km_since_service", "load_factor"):
        lo, hi = df[col].min(), df[col].max()
        df[f"{col}_norm"] = (df[col] - lo) / (hi - lo)

    df["risk_score"] = (
        (df["km_since_service_norm"] + df["load_factor_norm"]) / 2 * 100
    ).round(1)
    return df


def main() -> None:
    df = pd.read_csv("fleet_history.csv")

    # ── 1. Show which columns separate the two groups ──────────────────────
    print("=" * 60)
    print("GROUP COMPARISON  (broke_down=1 vs broke_down=0)")
    compare_groups(df)
    print()
    print("Observation: km_since_service and load_factor show the")
    print("largest positive difference for the broke-down group.")
    print("odometer_km and age_years show almost no difference — the")
    print("obvious guesses (old/high-mileage = risky) do not hold.")

    # ── 2. Build and print the risk ranking ────────────────────────────────
    scored = build_risk_score(df)
    ranked = scored[["car_id", "km_since_service", "load_factor", "risk_score", "broke_down"]]
    ranked = ranked.sort_values("risk_score", ascending=False).reset_index(drop=True)
    ranked.index += 1   # rank starts at 1

    print()
    print("=" * 60)
    print("RISK RANKING  (highest risk first)")
    print(f"{'Rank':<6} {'Car ID':<12} {'km_since_svc':>14} {'load':>8} {'risk':>8} {'broke':>7}")
    print("-" * 60)
    for rank, row in ranked.iterrows():
        print(
            f"{rank:<6} {row['car_id']:<12} {int(row['km_since_service']):>14} "
            f"{row['load_factor']:>8.2f} {row['risk_score']:>8.1f} {int(row['broke_down']):>7}"
        )


if __name__ == "__main__":
    main()
