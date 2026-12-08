"""Small-displacement linear elasticity for 2D pin-jointed trusses.

K = B diag(E A / L) B.T, where B is the member part of the existing
joint-equilibrium matrix. Input E is in GPa; displacement is returned in m.
Only homogeneous, axis-aligned displacement restraints are supported.
"""

from dataclasses import dataclass
import numpy as np

from .statics import EquilibriumSystem, Solution
from .domain import Truss
from .verification import VerificationSettings


@dataclass
class StiffnessSolution:
    solution: Solution
    displacements: list
    diagnostics: dict


class StiffnessSolver:
    def solve(
        self, truss: Truss, system: EquilibriumSystem, settings: VerificationSettings
    ) -> StiffnessSolution:
        point_index = {pid: i for i, pid in enumerate(system.joint_ids)}
        supports = {support.id: support for support in truss.supports}
        materials = {material.id: material for material in truss.materials}
        member_by_id = {member.id: member for member in truss.members}
        member_unknowns = [u for u in system.unknowns if u.kind == "member"]
        member_columns = [
            i for i, u in enumerate(system.unknowns) if u.kind == "member"
        ]
        b_matrix = system.matrix[:, member_columns]
        axial_stiffness = np.array(
            [
                materials[member_by_id[u.owner_id].material].modulus
                * 1e9
                * materials[member_by_id[u.owner_id].material].area
                / system.geometries[u.owner_id].length
                for u in member_unknowns
            ]
        )
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            stiffness = (b_matrix * axial_stiffness) @ b_matrix.T
        if not np.all(np.isfinite(stiffness)):
            raise ValueError("Stiffness matrix contains non-finite values")
        reaction_dofs = {
            i: 2 * point_index[supports[u.owner_id].point] + (u.axis.value == "y")
            for i, u in enumerate(system.unknowns)
            if u.kind == "reaction"
        }
        fixed = sorted(set(reaction_dofs.values()))
        free = np.array(
            [i for i in range(len(system.rhs)) if i not in fixed], dtype=int
        )
        reduced = stiffness[np.ix_(free, free)]
        external = -system.rhs
        rhs = external[free]
        displacement = np.zeros(len(system.rhs))
        if len(free):
            eigenvalues = np.linalg.eigvalsh(reduced)
            if eigenvalues[0] <= 0:
                raise ValueError(
                    "The restrained stiffness matrix is not numerically positive definite"
                )
            condition = float(eigenvalues[-1] / eigenvalues[0])
            displacement[free] = np.linalg.solve(reduced, rhs)
        else:
            condition = 1.0  # no unconstrained degrees of freedom
        member_forces = -axial_stiffness * (b_matrix.T @ displacement)
        reactions = stiffness @ displacement - external
        values = np.empty(len(system.unknowns))
        values[member_columns] = member_forces
        for index, dof in reaction_dofs.items():
            values[index] = reactions[dof]
        if not np.all(np.isfinite(values)) or not np.all(np.isfinite(displacement)):
            raise ValueError("The stiffness solution contains non-finite values")
        error = reduced @ displacement[free] - rhs
        scales = np.abs(reduced) @ np.abs(displacement[free]) + np.abs(rhs)
        limits = settings.residual_atol + settings.residual_rtol * scales
        reduced_labels = [
            f"{system.joint_ids[i // 2]}:u{'x' if i % 2 == 0 else 'y'}" for i in free
        ]
        rows = [
            {
                "point": pid,
                "ux_m": float(displacement[2 * i]),
                "uy_m": float(displacement[2 * i + 1]),
                "magnitude_m": float(np.hypot(*displacement[2 * i : 2 * i + 2])),
            }
            for i, pid in enumerate(system.joint_ids)
        ]
        diagnostics = {
            "matrix": reduced.tolist(),
            "rhs": rhs.tolist(),
            "dofs": reduced_labels,
            "condition_number": condition if np.isfinite(condition) else None,
            "condition_infinite": not bool(np.isfinite(condition)),
            "free_dofs": len(free),
            "restrained_dofs": len(fixed),
            "residual_N": error.tolist(),
            "limits_N": limits.tolist(),
            "passed": bool(np.all(np.abs(error) <= limits)),
            "strain_energy_J": float(0.5 * displacement @ stiffness @ displacement),
            "half_external_work_J": float(0.5 * displacement @ external),
        }
        residual = float(
            np.max(np.abs(system.matrix @ values - system.rhs), initial=0.0)
        )
        return StiffnessSolution(Solution(values, residual), rows, diagnostics)
