"""Generic, domain-independent insights for any CSV/Excel dataset.

Produces everything the dashboard needs: KPIs, trend over time,
category breakdowns, correlations, outliers, a data-quality score
and plain-English insight sentences.
"""
import math

import numpy as np
import pandas as pd

PREFERRED_MEASURES = (
    "revenue", "sales", "amount", "profit", "total",
    "price", "cost", "income", "marks", "score", "quantity", "units",
)


def _num(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return round(number, 2) if math.isfinite(number) else None


def _is_id_like(name: str, series: pd.Series) -> bool:
    lowered = name.lower()
    looks_like_id = lowered == "id" or lowered.endswith(("_id", "id_", "_code", "_no", "_number"))
    clean = series.dropna()
    is_sequence = False
    if len(clean) > 10 and pd.api.types.is_integer_dtype(clean):
        steps = clean.sort_values().diff().dropna()
        is_sequence = clean.is_unique and bool((steps == 1).all())
    return looks_like_id or is_sequence


def _pick_measures(df, numeric_columns):
    measures = [
        c for c in numeric_columns
        if c in df.columns and not _is_id_like(c, df[c])
    ]

    def rank(col):
        for i, key in enumerate(PREFERRED_MEASURES):
            if key in col.lower():
                return i
        return len(PREFERRED_MEASURES)

    return sorted(measures, key=rank)


def _pick_dimensions(df, categorical_columns, date_columns, measures):
    dims = []
    for col in categorical_columns:
        if col in date_columns or col in measures or col not in df.columns:
            continue
        unique = df[col].nunique(dropna=True)
        if 2 <= unique <= 30:
            dims.append((unique, col))
    return [col for _, col in sorted(dims)]


def _pick_date(df, date_columns):
    for col in date_columns:
        if col not in df.columns:
            continue
        parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().mean() >= 0.8 and parsed.nunique() > 2:
            return col, parsed
    return None, None


def _time_series(df, parsed, measures):
    span_days = max((parsed.max() - parsed.min()).days, 1)
    if span_days <= 62:
        freq, label = "D", "Daily"
    elif span_days <= 400:
        freq, label = "W", "Weekly" if span_days <= 180 else "Monthly"
        if span_days > 180:
            freq = "M"
    else:
        freq, label = "M", "Monthly"
    if freq == "M":
        period = parsed.dt.to_period("M").dt.to_timestamp()
    elif freq == "W":
        period = parsed.dt.to_period("W").dt.start_time
    else:
        period = parsed.dt.normalize()

    work = df[measures[:3]].copy()
    work["__period"] = period
    grouped = work.dropna(subset=["__period"]).groupby("__period")[measures[:3]].sum().sort_index()
    points = []
    for stamp, row in grouped.iterrows():
        item = {"period": stamp.strftime("%Y-%m-%d")}
        for m in measures[:3]:
            item[m] = _num(row[m])
        points.append(item)
    return {"granularity": label, "measures": measures[:3], "points": points[:200]}


def _breakdowns(df, dims, primary):
    out = []
    for dim in dims[:4]:
        labels = df[dim].astype(str).str.strip()
        valid = df[dim].notna() & ~labels.str.lower().isin(["nan", "none", "null", ""])
        grouped = (
            df[valid].groupby(labels[valid])[primary]
            .sum().sort_values(ascending=False).head(10)
        )
        total = float(df[primary].sum()) or 1.0
        out.append({
            "dimension": dim,
            "measure": primary,
            "items": [
                {"name": str(k), "value": _num(v), "share": round(float(v) / total * 100, 1)}
                for k, v in grouped.items()
            ],
        })
    return out


def _correlations(df, measures):
    if len(measures) < 2:
        return []
    corr = df[measures].corr(numeric_only=True)
    pairs = []
    for i, a in enumerate(corr.columns):
        for b in corr.columns[i + 1:]:
            value = corr.loc[a, b]
            if pd.notna(value) and abs(value) >= 0.5:
                pairs.append({"a": a, "b": b, "value": round(float(value), 2)})
    return sorted(pairs, key=lambda p: -abs(p["value"]))[:6]


def _outliers(df, measures):
    found = []
    for col in measures[:6]:
        series = df[col].dropna()
        if len(series) < 8:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        low, high = q1 - 3 * iqr, q3 + 3 * iqr
        mask = (series < low) | (series > high)
        if mask.sum():
            found.append({
                "column": col,
                "count": int(mask.sum()),
                "examples": [_num(v) for v in series[mask].head(5)],
                "lower_bound": _num(low),
                "upper_bound": _num(high),
            })
    return found


def _quality(df):
    cells = max(df.shape[0] * df.shape[1], 1)
    missing_pct = df.isna().sum().sum() / cells * 100
    dup_pct = df.duplicated().sum() / max(len(df), 1) * 100
    score = max(0, round(100 - missing_pct * 1.5 - dup_pct * 2))
    return {
        "score": int(score),
        "missing_percent": round(float(missing_pct), 2),
        "duplicate_percent": round(float(dup_pct), 2),
    }


def generate_insights(df: pd.DataFrame, column_types: dict) -> dict:
    measures = _pick_measures(df, column_types.get("numeric_columns", []))
    date_col, parsed = _pick_date(df, column_types.get("date_columns", []))
    dims = _pick_dimensions(
        df, column_types.get("categorical_columns", []),
        column_types.get("date_columns", []), measures,
    )
    primary = measures[0] if measures else None

    kpis = [
        {
            "label": m, "total": _num(df[m].sum()), "average": _num(df[m].mean()),
            "maximum": _num(df[m].max()), "minimum": _num(df[m].min()),
        }
        for m in measures[:4]
    ]

    time_series = None
    if date_col and measures:
        time_series = _time_series(df, parsed, measures)
        time_series["date_column"] = date_col

    breakdowns = _breakdowns(df, dims, primary) if primary and dims else []
    correlations = _correlations(df, measures)
    outliers = _outliers(df, measures)
    quality = _quality(df)

    sentences = []
    for b in breakdowns[:2]:
        if b["items"]:
            top = b["items"][0]
            sentences.append(
                f"{top['name']} is the top {b['dimension']} by {b['measure']}, "
                f"contributing {top['share']}% of the total."
            )
    if time_series and len(time_series["points"]) >= 2 and primary in time_series["measures"]:
        pts = time_series["points"]
        best = max(pts[:-1] if len(pts) >= 4 else pts, key=lambda p: p.get(primary) or 0)
        sentences.append(f"Highest {primary} was recorded in the period starting {best['period']}.")
        usable = pts[:-1] if len(pts) >= 4 else pts  # last period is often incomplete
        half = len(usable) // 2
        if half >= 1:
            first = sum((p.get(primary) or 0) for p in usable[:half]) / half
            last = sum((p.get(primary) or 0) for p in usable[-half:]) / half
            if first:
                change = (last - first) / abs(first) * 100
                direction = "up" if change >= 0 else "down"
                sentences.append(
                    f"Average {primary} per period is {direction} {abs(round(change, 1))}% "
                    f"in the later half compared with the earlier half."
                )
    for c in correlations[:2]:
        kind = "positively" if c["value"] > 0 else "negatively"
        sentences.append(f"{c['a']} and {c['b']} are {kind} correlated ({c['value']}).")
    for o in outliers[:2]:
        sentences.append(f"{o['column']} has {o['count']} unusual value(s) worth checking.")
    if quality["missing_percent"] > 0:
        sentences.append(f"{quality['missing_percent']}% of cells are missing; consider filling them.")

    return {
        "primary_measure": primary,
        "measures": measures,
        "dimensions": dims,
        "date_column": date_col,
        "kpis": kpis,
        "time_series": time_series,
        "breakdowns": breakdowns,
        "correlations": correlations,
        "outliers": outliers,
        "quality": quality,
        "summary": sentences,
    }