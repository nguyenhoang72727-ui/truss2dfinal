"""Additional report tables used only by tool windows and Excel exports."""

from dataclasses import dataclass
from .i18n import Translator


@dataclass
class ReportTable:
    title: str
    columns: list
    rows: list
    
def _tr(t, label):
    """Bản dịch của nhãn, hoặc chính nhãn tiếng Anh nếu chưa có bản dịch."""
    key = f"vt.{label}"
    text = t(key)
    return label if text == key else text


def verification_tables(result, lang="en"):
    d, v = result.diagnostics, result.verification
    status = lambda passed: "PASS" if passed else "FAIL"
    summary = [
        ["Status", result.status.value],
        ["Analysis method", result.method],
        ["κ(K_ff)", result.stiffness.get("condition_number")],
        [
            "Stiffness residual",
            status(result.stiffness["passed"]) if result.stiffness else "N/A",
        ],
        ["Strain energy (J)", result.stiffness.get("strain_energy_J")],
        ["Reliable", result.reliable],
        ["κ(A)", "∞" if d.get("condition_infinite") else d.get("condition_number")],
        ["Rank(A)", d.get("rank")],
        ["E_global", v.get("e_global")],
        ["E_relative", v.get("e_relative")],
        ["Max |e| (N)", result.residual],
        ["Residual rows", status(v["rows_passed"]) if v else "N/A"],
        ["Global error", status(v["global_passed"]) if v else "N/A"],
        ["External equilibrium", status(v["balance_passed"]) if v else "N/A"],
        ["Manual", v.get("manual", {}).get("status", "NOT_PROVIDED")],
    ]
    summary += [[key, val] for key, val in v.get("settings", {}).items()]
    residual = [
        [
            r[k]
            for k in (
                "equation",
                "lhs_N",
                "rhs_N",
                "residual_N",
                "absolute_N",
                "percent",
                "limit_N",
            )
        ]
        + [status(r["passed"])]
        for r in v.get("rows", [])
    ]
    matrix = [
        [eq, *row, rhs]
        for eq, row, rhs in zip(
            d.get("equations", []), d.get("matrix", []), d.get("rhs", [])
        )
    ]
    manual = [
        [
            r.get(k)
            for k in (
                "kind",
                "id",
                "axis",
                "predicted_N",
                "reference_N",
                "delta",
                "percent",
                "limit_N",
                "status",
                "error",
            )
        ]
        for r in v.get("manual", {}).get("rows", [])
    ]
    tables = {
        "summary": ReportTable("Summary", ["Metric", "Value"], summary),
        "residual": ReportTable(
            "Residuals",
            [
                "Equation",
                "Ax (N)",
                "b (N)",
                "e (N)",
                "|e| (N)",
                "Normalized %",
                "Limit (N)",
                "Status",
            ],
            residual,
        ),
        "balance": ReportTable(
            "External equilibrium",
            ["Component", "Value", "Unit", "Scale", "Limit", "Status"],
            [
                [
                    r["component"],
                    r["value"],
                    r["unit"],
                    r["scale"],
                    r["limit"],
                    status(r["passed"]),
                ]
                for r in v.get("balance", [])
            ],
        ),
        "matrix": ReportTable(
            "Matrix A and b",
            ["Equation", *d.get("unknowns", []), "b (N)"],
            matrix,
        ),
        "manual": ReportTable(
            "Manual comparison",
            [
                "Kind",
                "ID",
                "Axis",
                "Calculated (N)",
                "Reference (N)",
                "Δ (N)",
                "δ %",
                "Limit (N)",
                "Status",
                "Error",
            ],
            manual,
        ),
        "stress": ReportTable(
            "Member stress",
            ["ID", "Length (m)", "N (N)", "σ (Pa)", "σ (MPa)", "State"],
            [
                [
                    m.id,
                    m.length,
                    m.force,
                    m.stress,
                    m.stress / 1e6 if m.stress is not None else None,
                    m.state.value,
                ]
                for m in result.members
            ],
        ),
    }

    tables["displacements"] = ReportTable(
        "Displacements",
        ["Point", "ux (m)", "uy (m)", "Magnitude (m)"],
        [
            [r["point"], r["ux_m"], r["uy_m"], r["magnitude_m"]]
            for r in result.displacements
        ],
    )
    stiffness = result.stiffness
    tables["stiffness"] = ReportTable(
        "Stiffness matrix",
        ["Free DOF", *stiffness.get("dofs", []), "P_free (N)"],
        [
            [name, *row, rhs]
            for name, row, rhs in zip(
                stiffness.get("dofs", []),
                stiffness.get("matrix", []),
                stiffness.get("rhs", []),
            )
        ],
    )
    if lang != "en":  # Excel luôn gọi với lang mặc định "en" nên file xuất ra không đổi
        t = Translator(lang)
        for table in tables.values():
            table.title = _tr(t, table.title)
            table.columns = [_tr(t, c) for c in table.columns]
        for row in tables["summary"].rows:
            row[0] = _tr(t, row[0])
    return tables
