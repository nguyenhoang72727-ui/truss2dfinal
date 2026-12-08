"""Strict five-sheet input contract; cell errors retain sheet, row and column."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import zipfile
import zlib
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl import load_workbook

from ..core.domain import SUPPORTS
from ..core.serialization import to_float, truss_from_dict
from ..core.validation import TrussValidator

WORKBOOK_ERRORS = (
    zipfile.BadZipFile,
    InvalidFileException,
    OSError,
    EOFError,
    ValueError,
    KeyError,
    SyntaxError,
    zlib.error,
)

SCHEMA = {
    "01_Nodes": ("id", "name", "x_m", "y_m"),
    "02_Members": (
        "id",
        "name",
        "start_point",
        "end_point",
        "material",
        "material_name",
        "A_m2",
        "E_GPa",
        "density_kg_m3",
    ),
    "03_Supports": ("id", "name", "point", "type"),
    "04_Loads": ("id", "name", "point", "Fx_N", "Fy_N"),
    "05_Manual": ("kind", "id", "axis", "value", "unit"),
}
OPTIONAL = {"name", "material_name", "density_kg_m3", "axis", "value"}
NUMERIC = {"x_m", "y_m", "A_m2", "E_GPa", "density_kg_m3", "Fx_N", "Fy_N", "value"}


@dataclass(frozen=True)
class CellError:
    sheet: str
    row: int
    column: str
    message: str

    def __str__(self):
        return f"{self.sheet} | row {self.row} | {self.column}: {self.message}"


class ExcelImportError(ValueError):
    def __init__(self, errors):
        self.errors = errors
        super().__init__("\n".join(map(str, errors)))


class ExcelReader:
    def read(self, source):
        raw = (
            Path(source).read_bytes()
            if isinstance(source, (str, Path))
            else source.read()
        )
        if len(raw) > 8 * 1024 * 1024:
            raise ExcelImportError(
                [CellError("Workbook", 0, "file", "File exceeds 8 MiB")]
            )
        try:
            with zipfile.ZipFile(BytesIO(raw)) as archive:
                if sum(i.file_size for i in archive.infolist()) > 64 * 1024 * 1024:
                    raise ValueError("Expanded workbook exceeds 64 MiB")
            book = load_workbook(BytesIO(raw), read_only=True, data_only=False)
        except WORKBOOK_ERRORS as exc:
            raise ExcelImportError(
                [CellError("Workbook", 0, "file", f"Invalid xlsx: {exc}")]
            ) from exc
        errors, tables = [], {}
        try:
            for name, columns in SCHEMA.items():
                if name not in book.sheetnames:
                    if name != "05_Manual":
                        errors.append(
                            CellError(name, 1, "sheet", "Required sheet missing")
                        )
                    tables[name] = []
                    continue
                sheet = book[name]
                if sheet.max_row > 10001 or sheet.max_column > 50:
                    errors.append(
                        CellError(
                            name, 1, "sheet", "Maximum 10,000 rows and 50 columns"
                        )
                    )
                    tables[name] = []
                    continue
                cells = sheet.iter_rows()
                headers = [
                    str(c.value).strip() if c.value is not None else ""
                    for c in next(cells, [])
                ]
                if name == "05_Manual" and not any(headers):
                    tables[name] = []
                    continue
                for column in columns:
                    if column not in headers and column not in OPTIONAL:
                        errors.append(
                            CellError(name, 1, column, "Required header missing")
                        )
                if len([h for h in headers if h]) != len(set(h for h in headers if h)):
                    errors.append(CellError(name, 1, "header", "Duplicate column"))
                rows = []
                for number, cells_row in enumerate(cells, 2):
                    if all(c.value is None for c in cells_row):
                        continue
                    row = {"_row": number}
                    for column, cell in zip(headers, cells_row):
                        if not column:
                            continue
                        value = cell.value
                        if cell.data_type == "f":
                            errors.append(
                                CellError(
                                    name,
                                    number,
                                    column,
                                    "Formula cells are not input numbers; paste values",
                                )
                            )
                            value = None
                        if column in NUMERIC:
                            blank = value is None or (
                                isinstance(value, str) and not value.strip()
                            )
                            if blank:
                                if column in {"Fx_N", "Fy_N", "density_kg_m3"}:
                                    value = 0.0
                                elif column != "value":
                                    errors.append(
                                        CellError(
                                            name,
                                            number,
                                            column,
                                            "Required number is blank",
                                        )
                                    )
                            else:
                                parsed = to_float(value)
                                if parsed is None:
                                    errors.append(
                                        CellError(
                                            name,
                                            number,
                                            column,
                                            f"Invalid number: {value!r}",
                                        )
                                    )
                                if parsed is not None and (
                                    (column in {"A_m2", "E_GPa"} and parsed <= 0)
                                    or (column == "density_kg_m3" and parsed < 0)
                                ):
                                    errors.append(
                                        CellError(
                                            name,
                                            number,
                                            column,
                                            "Must be positive (density may be zero)",
                                        )
                                    )
                                value = parsed
                        else:
                            value = "" if value is None else str(value).strip()
                            if column not in OPTIONAL and not value:
                                errors.append(
                                    CellError(
                                        name, number, column, "Required value is blank"
                                    )
                                )
                        row[column] = value
                    rows.append(row)
                tables[name] = rows
        except WORKBOOK_ERRORS as exc:
            raise ExcelImportError(
                [CellError("Workbook", 0, "file", f"Invalid xlsx: {exc}")]
            ) from exc
        finally:
            book.close()
        if errors:
            raise ExcelImportError(errors)
        data = {
            "points": [],
            "members": [],
            "materials": [],
            "supports": [],
            "loads": [],
            "manual": [],
        }
        for row in tables["01_Nodes"]:
            data["points"].append(
                dict(id=row["id"], name=row.get("name", ""), x=row["x_m"], y=row["y_m"])
            )
        materials = {}
        for row in tables["02_Members"]:
            mat = dict(
                id=row["material"],
                name=row.get("material_name", ""),
                A=row["A_m2"],
                E=row["E_GPa"],
                density=row.get("density_kg_m3", 0.0),
            )
            if mat["id"] in materials and materials[mat["id"]] != mat:
                errors.append(
                    CellError(
                        "02_Members",
                        row["_row"],
                        "material",
                        "Conflicting properties for the same material ID",
                    )
                )
            materials[mat["id"]] = mat
            data["members"].append(
                {
                    k: row.get(k, "")
                    for k in ("id", "name", "start_point", "end_point", "material")
                }
            )
        data["materials"] = list(materials.values())
        data["supports"] = [
            {k: r.get(k, "") for k in ("id", "name", "point", "type")}
            for r in tables["03_Supports"]
        ]
        data["loads"] = [
            dict(
                id=r["id"],
                name=r.get("name", ""),
                point=r["point"],
                Fx=r["Fx_N"],
                Fy=r["Fy_N"],
            )
            for r in tables["04_Loads"]
        ]
        data["manual"] = [
            {k: r.get(k) for k in SCHEMA["05_Manual"]} for r in tables["05_Manual"]
        ]
        truss = truss_from_dict(data)
        # Semantic errors are mapped back to their source cell, never hidden by a solver status.
        issue_columns = {
            "point_missing_value": ("01_Nodes", "x_m/y_m"),
            "points_coincident": ("01_Nodes", "x_m/y_m"),
            "point_isolated": ("01_Nodes", "id"),
            "material_bad_value": ("02_Members", "A_m2/E_GPa/density_kg_m3"),
            "member_bad_point": ("02_Members", "start_point/end_point"),
            "member_bad_material": ("02_Members", "material"),
            "member_same_point": ("02_Members", "start_point/end_point"),
            "member_zero_length": ("02_Members", "start_point/end_point"),
            "member_duplicate": ("02_Members", "start_point/end_point"),
            "load_bad_point": ("04_Loads", "point"),
            "load_not_number": ("04_Loads", "Fx_N/Fy_N"),
            "support_bad_point": ("03_Supports", "point"),
            "support_bad_type": ("03_Supports", "type"),
            "support_duplicate_point": ("03_Supports", "point"),
            "no_points": ("01_Nodes", "id"),
            "no_members": ("02_Members", "id"),
            "no_supports": ("03_Supports", "id"),
        }
        table_names = dict(
            points="01_Nodes",
            members="02_Members",
            materials="02_Members",
            supports="03_Supports",
            loads="04_Loads",
        )
        for issue in TrussValidator().validate(truss):
            sheet, column = issue_columns.get(
                issue.code,
                (table_names.get(issue.params.get("table"), "01_Nodes"), "id"),
            )
            rid = issue.params.get("id", issue.params.get("a"))
            candidates = [
                r
                for r in tables[sheet]
                if r.get("id") == rid
                or (issue.code == "material_bad_value" and r.get("material") == rid)
                or (
                    issue.code == "support_duplicate_point"
                    and r.get("point") == issue.params.get("point")
                )
                or (
                    issue.code == "member_duplicate"
                    and {r.get("start_point"), r.get("end_point")}
                    == {issue.params.get("a"), issue.params.get("b")}
                )
            ]
            errors.append(
                CellError(
                    sheet,
                    candidates[-1]["_row"] if candidates else 2,
                    column,
                    f"{issue.code}: {issue.params}",
                )
            )
        valid_keys = {("member", m.id, "") for m in truss.members}
        valid_keys.update(
            ("reaction", s.id, a.value)
            for s in truss.supports
            if s.kind in SUPPORTS
            for a in SUPPORTS.get(s.kind).reaction_axes
        )
        seen = set()
        for row in tables["05_Manual"]:
            key = (row.get("kind"), row.get("id"), row.get("axis") or "")
            if key not in valid_keys or key in seen:
                errors.append(
                    CellError(
                        "05_Manual",
                        row["_row"],
                        "kind/id/axis",
                        "Unknown or duplicate reference",
                    )
                )
            seen.add(key)
            if row.get("unit") not in ("N", "kN"):
                errors.append(
                    CellError("05_Manual", row["_row"], "unit", "Expected N or kN")
                )
        if errors:
            raise ExcelImportError(errors)
        return truss
