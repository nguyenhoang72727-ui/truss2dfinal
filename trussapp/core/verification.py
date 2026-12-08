"""Numerical verification of the existing solution; never solves a second system.

All internal forces and absolute tolerances are in N. Matrix norm is spectral
(2-norm); vector norms are Euclidean. Percentages are 100 times the ratio.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
import numpy as np


@dataclass(frozen=True)
class VerificationSettings:
    residual_atol: float = 1e-6
    residual_rtol: float = 1e-9
    manual_atol: float = 1e-3  # 1e-6 kN
    manual_rtol: float = 1e-4
    condition_limit: float = 1e7
    moment_atol: float = 1e-6  # N m

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Verification settings must be an object")
        settings = cls(**data)
        for key, value in asdict(settings).items():
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(f"Invalid {key}")
        if settings.condition_limit < 1:
            raise ValueError("condition_limit must be >= 1")
        return settings


def unknown_label(unknown):
    return (
        f"N:{unknown.owner_id}"
        if unknown.kind == "member"
        else f"R:{unknown.owner_id}:{unknown.axis.value}"
    )


def matrix_diagnostics(system, rank, singular_values=None):
    values = (
        np.linalg.svd(system.matrix, compute_uv=False)
        if singular_values is None
        else singular_values
    )
    kappa = (
        float(values[0] / values[-1]) if values.size and values[-1] > 0 else math.inf
    )
    return {
        "matrix": system.matrix.tolist(),
        "rhs": system.rhs.tolist(),
        "equations": [
            f"{pid}:{axis}" for pid in system.joint_ids for axis in ("Fx", "Fy")
        ],
        "unknowns": [unknown_label(u) for u in system.unknowns],
        "rank": rank,
        "matrix_norm": float(values[0]) if values.size else 0.0,
        "condition_number": kappa if math.isfinite(kappa) else None,
        "condition_infinite": not math.isfinite(kappa),
    }


def compare_manual(result, manual, settings=None):
    """Compare explicit (kind, id, axis, value, unit) references; blank is skipped.

    No label guessing. Members use member ID; reactions use support ID + x/y.
    Blank manual table -> NOT_PROVIDED, not an unconditional PASS.
    """
    from .serialization import to_float

    settings = settings or VerificationSettings()
    lookup = {("member", m.id, ""): m.force for m in result.members}
    lookup.update(
        {("reaction", r.support_id, r.axis): r.value for r in result.reactions}
    )
    rows = []
    if not isinstance(manual, list):
        return {
            "status": "FAIL",
            "rows": [{"status": "ERROR", "error": "Manual must be a list"}],
        }
    seen = set()
    for index, item in enumerate(manual, 1):
        if not isinstance(item, dict):
            rows.append(
                {"row": index, "status": "ERROR", "error": "Expected an object"}
            )
            continue
        row = dict(item, row=index)
        key = (item.get("kind"), str(item.get("id", "")), item.get("axis") or "")
        if item.get("value") is None or item.get("value") == "":
            rows.append(dict(row, status="SKIP", delta=None, percent=None))
            continue
        value = to_float(item.get("value"))
        unit = item.get("unit", "N")
        error = (
            "Invalid number"
            if value is None
            else (
                "Unit must be N or kN"
                if unit not in ("N", "kN")
                else (
                    "Duplicate reference"
                    if key in seen
                    else "Unknown reference" if key not in lookup else None
                )
            )
        )
        seen.add(key)
        if error:
            rows.append(dict(row, status="ERROR", error=error))
            continue
        reference = value * (1000.0 if unit == "kN" else 1.0)
        predicted = lookup[key]
        delta = abs(predicted - reference)
        limit = settings.manual_atol + settings.manual_rtol * abs(reference)
        rows.append(
            dict(
                row,
                predicted_N=predicted,
                reference_N=reference,
                delta=delta,
                percent=100 * delta / abs(reference) if reference != 0 else None,
                limit_N=limit,
                status="PASS" if delta <= limit else "FAIL",
            )
        )
    active = [r for r in rows if r["status"] != "SKIP"]
    status = (
        "NOT_PROVIDED"
        if not active
        else "PASS" if all(r["status"] == "PASS" for r in active) else "FAIL"
    )
    return {"status": status, "rows": rows}


def verify_solution(truss, system, values, result, settings):
    a, b, x = system.matrix, system.rhs, values
    ax = a @ x
    residual = ax - b
    scales = np.abs(a) @ np.abs(x) + np.abs(b)
    relative = np.divide(
        np.abs(residual), scales, out=np.zeros_like(residual), where=scales > 0
    )
    limits = settings.residual_atol + settings.residual_rtol * scales
    rows = [
        {
            "equation": f"{pid}:{axis}",
            "lhs_N": float(ax[i]),
            "rhs_N": float(b[i]),
            "residual_N": float(residual[i]),
            "absolute_N": float(abs(residual[i])),
            "scale_N": float(scales[i]),
            "percent": float(100 * relative[i]),
            "limit_N": float(limits[i]),
            "passed": bool(abs(residual[i]) <= limits[i]),
        }
        for i, (pid, axis) in enumerate(
            (p, axis) for p in system.joint_ids for axis in ("Fx", "Fy")
        )
    ]
    norm_e = float(np.linalg.norm(residual))
    denominator = float(
        result.diagnostics["matrix_norm"] * np.linalg.norm(x) + np.linalg.norm(b)
    )
    global_error = norm_e / denominator if denominator else 0.0
    relative_denominator = float(np.linalg.norm(scales))
    e_relative = norm_e / relative_denominator if relative_denominator else 0.0
    # External loads and reactions only; internal forces cancel pairwise.
    points = {p.id: p for p in truss.points}
    terms = [(points[l.point], l.fx, l.fy) for l in truss.loads]
    terms += [
        (
            points[r.point],
            r.value if r.axis == "x" else 0.0,
            r.value if r.axis == "y" else 0.0,
        )
        for r in result.reactions
    ]
    components = (
        [fx for _, fx, _ in terms],
        [fy for _, _, fy in terms],
        [p.x * fy - p.y * fx for p, fx, fy in terms],
    )
    balance = []
    force_scale = math.fsum(math.hypot(fx, fy) for _, fx, fy in terms)
    for label, vals, atol, unit in zip(
        ("ΣFx", "ΣFy", "ΣM@(0,0)"),
        components,
        (settings.residual_atol, settings.residual_atol, settings.moment_atol),
        ("N", "N", "N m"),
    ):
        total, scale = math.fsum(vals), math.fsum(abs(v) for v in vals)
        # Cross-axis roundoff scales with the whole external force system.
        # A nominally zero horizontal reaction must not use itself as its only scale.
        if unit == "N":
            scale = max(scale, force_scale)
        limit = atol + settings.residual_rtol * scale
        balance.append(
            {
                "component": label,
                "value": total,
                "scale": scale,
                "limit": limit,
                "unit": unit,
                "passed": abs(total) <= limit,
            }
        )
    return {
        "rows": rows,
        "e_global": global_error,
        "e_relative": e_relative,
        "global_passed": norm_e
        <= settings.residual_atol + settings.residual_rtol * denominator,
        "rows_passed": all(r["passed"] for r in rows),
        "balance": balance,
        "balance_passed": all(r["passed"] for r in balance),
        "solution": values.tolist(),
        "settings": asdict(settings),
        "manual": compare_manual(result, truss.manual, settings),
    }
