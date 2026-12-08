"""Validate, classify, solve, verify, and build the existing free-body views."""

from __future__ import annotations

import numpy as np

from .domain import Truss
from .results import AnalysisResult, AnalysisStatus, Issue
from .statics import EquilibriumAssembler, EquilibriumSolver, StabilityAnalyzer
from .stiffness import StiffnessSolver
from .validation import TrussValidator
from .verification import VerificationSettings, matrix_diagnostics, verify_solution
from .views import JointViewBuilder, MemberViewBuilder, ResultAssembler


class TrussAnalysisService:
    def __init__(
        self,
        validator=None,
        assembler=None,
        stability=None,
        solver=None,
        stiffness_solver=None,
    ):
        self._validator = validator or TrussValidator()
        self._assembler = assembler or EquilibriumAssembler()
        self._stability = stability or StabilityAnalyzer()
        self._solver = solver or EquilibriumSolver()
        self._stiffness = stiffness_solver or StiffnessSolver()

    def analyze(self, truss: Truss) -> AnalysisResult:
        issues = self._validator.validate(truss)
        if issues:
            return AnalysisResult(AnalysisStatus.INVALID_INPUT, issues=issues)
        system = self._assembler.assemble(truss)
        report = self._stability.analyze(system)
        counts = {
            "points": system.n_joints,
            "members": system.n_members,
            "reactions": system.n_reactions,
            "equations": report.equations,
            "unknowns": report.unknowns,
            "degree": report.degree,
            "mechanisms": report.mechanisms,
        }
        result = AnalysisResult(report.status, counts=counts)
        result.diagnostics = matrix_diagnostics(
            system, report.rank, report.singular_values
        )
        settings = VerificationSettings.from_dict(truss.verification_settings)
        use_stiffness = truss.analysis_method == "stiffness" or (
            truss.analysis_method == "auto"
            and report.status is AnalysisStatus.INDETERMINATE
        )
        result.method = "stiffness" if use_stiffness else "equilibrium"
        eligible = (
            (AnalysisStatus.SOLVED, AnalysisStatus.INDETERMINATE)
            if use_stiffness
            else (AnalysisStatus.SOLVED,)
        )
        if report.status not in eligible:
            result.issues.append(Issue(f"status_{report.status.value}", report.params))
            return result
        try:
            if use_stiffness:
                solved = self._stiffness.solve(truss, system, settings)
                solution = solved.solution
                result.displacements, result.stiffness = (
                    solved.displacements,
                    solved.diagnostics,
                )
            else:
                solution = self._solver.solve(system)
            if not np.all(np.isfinite(solution.values)):
                raise ValueError("Solution contains non-finite values")
        except (np.linalg.LinAlgError, FloatingPointError, ValueError) as exc:
            result.status = AnalysisStatus.NUMERICAL_FAILURE
            result.issues.append(Issue("numerical_failure", {"reason": str(exc)}))
            return result
        result.status = AnalysisStatus.SOLVED
        assembler = ResultAssembler(
            truss, system.unknowns, solution.values, system.geometries
        )
        result.members, result.reactions = assembler.members(), assembler.reactions()
        result.residual = solution.residual
        result.verification = verify_solution(
            truss, system, solution.values, result, settings
        )
        self._evaluate_reliability(result, settings)
        joints = JointViewBuilder(
            truss, result.members, result.reactions, system.geometries
        )
        members = MemberViewBuilder(truss, result.members, system.geometries)
        result.joint_views = {
            point.id: joints.build(point.id) for point in truss.points
        }
        result.member_views = {
            member.id: members.build(member.id) for member in truss.members
        }
        return result

    @staticmethod
    def _evaluate_reliability(result, settings):
        conditions = [("A", result.diagnostics["condition_number"])]
        if result.stiffness:
            conditions.append(("K_ff", result.stiffness["condition_number"]))
        condition_ok = True
        for matrix, value in conditions:
            if value is None or value > settings.condition_limit:
                condition_ok = False
                code = (
                    "ill_conditioned" if matrix == "A" else "stiffness_ill_conditioned"
                )
                result.issues.append(
                    Issue(code, {"kappa": value, "limit": settings.condition_limit})
                )
        checks = (
            result.verification["rows_passed"],
            result.verification["global_passed"],
            result.verification["balance_passed"],
            result.stiffness.get("passed", True),
        )
        verification_ok = all(checks)
        result.reliable = condition_ok and verification_ok
        if not verification_ok:
            result.issues.append(Issue("verification_failed"))
