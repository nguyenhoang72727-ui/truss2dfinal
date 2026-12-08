"""Five-sheet editable input template and nine-sheet numeric result snapshot."""

import math
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.drawing.image import Image
from openpyxl.worksheet.datavalidation import DataValidation
from .excel_reader import SCHEMA
from ..presentation.verification_panels import verification_tables
from ..presentation.force_plot import plot_png


def add_sheet(book, name, columns, rows):
    sheet = book.create_sheet(name)
    sheet.append(columns)
    for row in rows:
        sheet.append(row)
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"  # user IDs are never executable Excel formulas
            elif isinstance(cell.value, float):
                cell.number_format = (
                    "0.00000000000000E+00"
                    if cell.value
                    and (abs(cell.value) < 1e-6 or abs(cell.value) >= 1e10)
                    else "0.###############"
                )
    for cell in sheet[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill("solid", fgColor="24476B")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    sheet.row_dimensions[1].height = 32
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        letter = column[0].column_letter
        sheet.column_dimensions[letter].width = min(
            48, max(18, max(len(str(c.value or "")) for c in column) + 2)
        )
    return sheet


class ExcelWriter:
    def write_input(self, truss, target):
        book = Workbook()
        book.remove(book.active)
        mats = {m.id: m for m in truss.materials}
        add_sheet(
            book,
            "01_Nodes",
            SCHEMA["01_Nodes"],
            [[p.id, p.name, p.x, p.y] for p in truss.points],
        )
        members = []
        for m in truss.members:
            mat = mats.get(m.material)
            members.append(
                [
                    m.id,
                    m.name,
                    m.start_point,
                    m.end_point,
                    m.material,
                    mat.name if mat else "",
                    mat.area if mat else None,
                    mat.modulus if mat else None,
                    mat.density if mat else None,
                ]
            )
        add_sheet(book, "02_Members", SCHEMA["02_Members"], members)
        supports = add_sheet(
            book,
            "03_Supports",
            SCHEMA["03_Supports"],
            [[s.id, s.name, s.point, s.kind] for s in truss.supports],
        )
        add_sheet(
            book,
            "04_Loads",
            SCHEMA["04_Loads"],
            [[l.id, l.name, l.point, l.fx, l.fy] for l in truss.loads],
        )
        manual = add_sheet(
            book,
            "05_Manual",
            SCHEMA["05_Manual"],
            [[r.get(k) for k in SCHEMA["05_Manual"]] for r in truss.manual],
        )
        for sheet, formula, region in (
            (supports, '"pin,roller_y,roller_x"', "D2:D10001"),
            (manual, '"member,reaction"', "A2:A10001"),
            (manual, '"N,kN"', "E2:E10001"),
        ):
            validation = DataValidation(type="list", formula1=formula)
            validation.errorTitle = "Invalid value"
            validation.error = "Choose a listed value"
            validation.showErrorMessage = True
            sheet.add_data_validation(validation)
            validation.add(region)
        book.save(target)

    def write_results(self, truss, result, target):
        if not result.solved:
            raise ValueError("Calculate a valid, stable model before exporting results")
        book = Workbook()
        book.remove(book.active)
        tables = verification_tables(result)
        add_sheet(
            book,
            "01_Summary",
            tables["summary"].columns,
            tables["summary"].rows
            + [
                [
                    "Export type",
                    "Snapshot; recalculate in the application after editing inputs",
                ]
            ]
            + [[i.code, str(i.params)] for i in result.issues],
        )
        displacement = {r["point"]: r for r in result.displacements}
        add_sheet(
            book,
            "02_Nodes",
            ["ID", "Name", "x (m)", "y (m)", "ux (m)", "uy (m)", "Magnitude (m)"],
            [
                [
                    p.id,
                    p.name,
                    p.x,
                    p.y,
                    *[
                        displacement.get(p.id, {}).get(key, "N/A")
                        for key in ("ux_m", "uy_m", "magnitude_m")
                    ],
                ]
                for p in truss.points
            ],
        )
        mats = {m.id: m for m in truss.materials}

        add_sheet(
            book,
            "03_Members",
            [
                "ID",
                "Start",
                "End",
                "Material",
                "L (m)",
                "c",
                "s",
                "N (N)",
                "A (m2)",
                "E (GPa)",
                "σ (Pa)",
                "State",
            ],
            [
                [
                    m.id,
                    m.start_point,
                    m.end_point,
                    m.material,
                    m.length,
                    math.cos(math.radians(m.angle_deg)),
                    math.sin(math.radians(m.angle_deg)),
                    m.force,
                    mats[m.material].area,
                    mats[m.material].modulus,
                    m.stress,
                    m.state.value,
                ]
                for m in result.members
            ],
        )
        add_sheet(
            book,
            "04_Reactions",
            ["Support", "Point", "Axis", "Value (N)"],
            [[r.support_id, r.point, r.axis, r.value] for r in result.reactions],
        )
        for name, key in (
            ("05_Residuals", "residual"),
            ("06_Manual", "manual"),
            ("07_Matrix", "matrix"),
            ("08_GlobalBalance", "balance"),
        ):
            add_sheet(
                book,
                name,
                tables[key].columns,
                [
                    ["N/A" if value is None else value for value in row]
                    for row in tables[key].rows
                ],
            )
        # Store raw solution alongside its explicit column ordering.
        matrix = book["07_Matrix"]
        matrix.append([])
        matrix.append(["Unknown", "Raw x (N)"])
        for key, value in zip(
            result.diagnostics["unknowns"], result.verification["solution"]
        ):
            matrix.append([key, value])
            matrix.cell(matrix.max_row, 1).data_type = "s"
        if result.stiffness:
            matrix.append([])
            matrix.append(["Reduced stiffness K_ff (N/m)"])
            matrix.append(tables["stiffness"].columns)
            for row in tables["stiffness"].rows:
                matrix.append(row)
                matrix.cell(matrix.max_row, 1).data_type = "s"
        image_sheet = add_sheet(
            book,
            "09_Visualization",
            ["Force diagram"],
            [["Forces in N; tension positive; thickness scales with |N|."]],
        )
        picture = Image(plot_png(truss, result))
        picture.width = 1000
        picture.height = 500
        image_sheet.add_image(picture, "A4")
        book.save(target)
