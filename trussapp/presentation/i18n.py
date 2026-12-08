"""English text shared by the web and desktop front ends."""

from __future__ import annotations

LANGUAGES = {"en": "English", "vi": "Tiếng Việt"}

EN = {
    "app.title": "2D PLANAR TRUSS ANALYSIS",
    "app.caption": "Units: m · N · E in 10⁹ Pa · A in m² · density in kg/m³",
    "ui.language": "Language",
    "ui.template": "Example",
    "ui.load_template": "Load example",
    "ui.back": "← Back to the truss",
    "ui.hint_overview": "Click a joint or a member to isolate it.",
    "ui.hint_joint": "Joint {name} isolated. Go back to the truss to choose another.",
    "ui.hint_member": "Member {name} isolated. Go back to the truss to choose another.",
    "ui.add_row": "+ Add row",
    "ui.delete": "Delete",
    "ui.open": "Open file",
    "ui.save": "Save file",
    "ui.status": "Status",
    "ui.legend": "Legend",
    "ui.legend_tension": "Tension",
    "ui.legend_compression": "Compression",
    "ui.legend_zero": "Zero force",
    "ui.error": "Error",
    "template.warren_example": "Warren truss (reference sketch)",
    "template.triangle": "Simple triangle",
    "template.warren_blank": "Warren truss, no loads",
    "template.cantilever_bracket": "Cantilever wall bracket",
    "template.pratt_example": "Pratt truss, 4 panels",
    "template.king_post_with_wind": "King-post roof truss with wind",
    "tab.points": "Points",
    "tab.members": "Members",
    "tab.materials": "Materials",
    "tab.loads": "Loads",
    "tab.supports": "Supports",
    "col.id": "ID",
    "col.name": "Name",
    "col.x": "x (m)",
    "col.y": "y (m)",
    "col.start_point": "Start",
    "col.end_point": "End",
    "col.material": "Material",
    "col.A": "A (m²)",
    "col.E": "E (10⁹ Pa)",
    "col.density": "Density (kg/m³)",
    "col.point": "Point",
    "col.Fx": "Fx (N)",
    "col.Fy": "Fy (N)",
    "col.type": "Support type",
    "support.pin": "Pin support (Rx, Ry)",
    "support.roller_y": "Roller support (Ry)",
    "support.roller_x": "Roller support (Rx)",
    "status.solved": "Solved: all reactions and member forces found.",
    "status.invalid_input": "Invalid input: fix the following errors.",
    "status.unstable_external": "Unstable: the supports cannot hold the truss.",
    "status.unstable_internal": "Unstable: the truss contains a mechanism.",
    "status.indeterminate": "Statically indeterminate: cannot be solved by statics alone.",
    "title.overview": "Truss",
    "title.joint": "Joint {name}",
    "title.member": "Member {name}",
    "table.reactions": "Support reactions",
    "table.members": "Member forces",
    "table.joint": "Forces acting on joint {name}",
    "table.member": "Forces acting on member {name}",
    "table.analysis": "Analysis",
    "c.name": "Name",
    "c.kind": "Type",
    "c.magnitude": "Magnitude",
    "c.unit": "Unit",
    "c.angle": "Angle (°)",
    "c.sense": "Direction",
    "c.fx": "Fx (N)",
    "c.fy": "Fy (N)",
    "c.support": "Support",
    "c.point": "Point",
    "c.state": "State",
    "c.force": "Force (N)",
    "c.length": "Length (m)",
    "c.start": "Start",
    "c.end": "End",
    "c.applied_by": "Applied by",
    "kind.member": "Member force",
    "kind.load": "Applied load",
    "kind.reaction": "Reaction",
    "state.tension": "Tension",
    "state.compression": "Compression",
    "state.zero": "Zero force",
    "sense.pull_toward": "pulls toward {other}",
    "sense.push_away": "pushes away from {other}",
    "sense.zero": "none",
    "dir.right": "right",
    "dir.left": "left",
    "dir.up": "up",
    "dir.down": "down",
    "balance.ok": "Equilibrium: ΣFx = {fx} N, ΣFy = {fy} N",
    "balance.bad": "NOT balanced: ΣFx = {fx} N, ΣFy = {fy} N",
    "an.points": "Joints (n)",
    "an.members": "Members (m)",
    "an.reactions": "Reaction components (r)",
    "an.equations": "Equations (2n)",
    "an.unknowns": "Unknowns (m + r)",
    "an.degree": "Degree of indeterminacy (m + r − 2n)",
    "an.mechanisms": "Mechanisms",
    "an.residual": "Max equilibrium residual (N)",
    "scene.member_force": "{name} = {value} N ({state})",
    "scene.at_end": "at {point}",
    "issue.no_points": "No points defined.",
    "issue.blank_id": "Row {row} of '{table}' has no id.",
    "issue.duplicate_id": "Duplicate id '{id}' in '{table}'.",
    "issue.point_missing_value": "Point '{id}': x and y are required.",
    "issue.no_members": "No members defined.",
    "issue.member_bad_point": "Member '{id}': point '{point}' not found.",
    "issue.member_same_point": "Member '{id}': start and end points are the same.",
    "issue.member_zero_length": "Member '{id}': length is zero.",
    "issue.member_bad_material": "Member '{id}': material '{material}' not found.",
    "issue.member_duplicate": "Two members connect the same joints {a} and {b}.",
    "issue.point_isolated": "Point '{id}' is not connected to any member.",
    "issue.material_bad_value": "Material '{id}': A and E must be positive, density cannot be negative.",
    "issue.load_bad_point": "Load '{id}': point '{point}' not found.",
    "issue.no_supports": "No supports defined.",
    "issue.support_bad_point": "Support '{id}': point '{point}' not found.",
    "issue.support_bad_type": "Support '{id}': unknown support type '{type}'.",
    "issue.support_duplicate_point": "More than one support at point '{point}'.",
    "issue.status_unstable_external": (
        "The supports cannot prevent rigid-body motion (reaction lines are parallel, concurrent "
        "or too few): {mechanisms} free motion(s)."
    ),
    "issue.status_unstable_internal": (
        "The truss has {mechanisms} internal mechanism(s): a part is not triangulated or is "
        "disconnected."
    ),
    "issue.status_indeterminate": (
        "Statically indeterminate (degree {degree}): the joint equations cannot give all "
        "member forces and {reactions} reaction components."
    ),
}

EN.update(
    {
        "ui.tools": "Tools…",
        "issue.load_not_number": "Load '{id}': {column} = '{value}' is not a valid number.",
        "issue.points_coincident": "Points '{a}' and '{b}' coincide within {epsilon} m.",
        "issue.member_zero_length": "Member '{id}': zero or near-zero length.",
        "issue.ill_conditioned": "Warning: κ(A) = {kappa} exceeds {limit}. Solution is not numerically reliable.",
        "issue.verification_failed": "Numerical equilibrium verification failed.",
        "issue.bad_verification_settings": "Verification tolerances must be finite and non-negative; κ limit >= 1.",
    }
)
EN.update(
    {
        "status.numerical_failure": "Numerical failure: check geometry and material stiffness.",
        "issue.numerical_failure": "The linear system could not be solved reliably: {reason}.",
        "issue.bad_analysis_method": "Analysis method must be auto, equilibrium, or stiffness.",
        "issue.stiffness_ill_conditioned": "Warning: κ(K_ff) = {kappa} exceeds {limit}. Displacements and forces may be inaccurate.",
    }
)

EN.update(
    {
        "tb.import_excel": "Import Excel",
        "tb.export_excel": "Export Excel",
        "tb.input_template": "Input template",
        "tb.validate": "Validate",
        "tb.tolerances": "Tolerances",
        "tb.manual": "Manual comparison",
        "tb.verification": "Verification",
        "tb.results_tool": "Stress / displacement",
        "tb.force": "Force widths",
        "tb.results": "Results",
        "tb.results_tip": "Show / hide the results panel (R)",
        "val.title": "Validation",
        "val.pass": "PASS: input data valid. Stability is checked when the model is solved.",
        "ui.ok": "OK",
    }
)

VI = {
    "app.title": "PHÂN TÍCH GIÀN PHẲNG 2D",
    "app.caption": "Đơn vị: m · N · E tính bằng 10⁹ Pa · A tính bằng m² · khối lượng riêng kg/m³",
    "ui.language": "Ngôn ngữ",
    "ui.template": "Ví dụ",
    "ui.load_template": "Nạp ví dụ",
    "ui.back": "← Quay lại giàn",
    "ui.hint_overview": "Bấm vào một nút hoặc một thanh để tách riêng.",
    "ui.hint_joint": "Đã tách nút {name}. Quay lại giàn để chọn nút khác.",
    "ui.hint_member": "Đã tách thanh {name}. Quay lại giàn để chọn thanh khác.",
    "ui.add_row": "+ Thêm dòng",
    "ui.delete": "Xóa",
    "ui.open": "Mở tệp",
    "ui.save": "Lưu tệp",
    "ui.status": "Trạng thái",
    "ui.legend": "Chú giải",
    "ui.legend_tension": "Kéo",
    "ui.legend_compression": "Nén",
    "ui.legend_zero": "Thanh 0",
    "ui.error": "Lỗi",
    "ui.tools": "Công cụ…",
    "ui.ok": "OK",
    "template.warren_example": "Giàn Warren (hình mẫu tham chiếu)",
    "template.triangle": "Tam giác đơn giản",
    "template.warren_blank": "Giàn Warren, không tải",
    "template.cantilever_bracket": "Giá đỡ tường dạng console",
    "template.pratt_example": "Giàn Pratt, 4 khoang",
    "template.king_post_with_wind": "Giàn mái king-post chịu gió",
    "tab.points": "Nút",
    "tab.members": "Thanh",
    "tab.materials": "Vật liệu",
    "tab.loads": "Lực",
    "tab.supports": "Gối",
    "col.id": "Mã",
    "col.name": "Tên",
    "col.x": "x (m)",
    "col.y": "y (m)",
    "col.start_point": "Đầu",
    "col.end_point": "Cuối",
    "col.material": "Vật liệu",
    "col.A": "A (m²)",
    "col.E": "E (10⁹ Pa)",
    "col.density": "Khối lượng riêng (kg/m³)",
    "col.point": "Nút",
    "col.Fx": "Fx (N)",
    "col.Fy": "Fy (N)",
    "col.type": "Loại gối",
    "support.pin": "Gối cố định (Rx, Ry)",
    "support.roller_y": "Gối con lăn (Ry)",
    "support.roller_x": "Gối con lăn (Rx)",
    "status.solved": "Đã giải: tìm được mọi phản lực và nội lực thanh.",
    "status.invalid_input": "Dữ liệu không hợp lệ: hãy sửa các lỗi sau.",
    "status.unstable_external": "Không ổn định: các gối không giữ được giàn.",
    "status.unstable_internal": "Không ổn định: giàn chứa cơ cấu (biến hình).",
    "status.indeterminate": "Siêu tĩnh: không thể giải chỉ bằng tĩnh học.",
    "status.numerical_failure": "Lỗi số: hãy kiểm tra hình học và độ cứng vật liệu.",
    "title.overview": "Giàn",
    "title.joint": "Nút {name}",
    "title.member": "Thanh {name}",
    "table.reactions": "Phản lực gối",
    "table.members": "Nội lực thanh",
    "table.joint": "Lực tác dụng lên nút {name}",
    "table.member": "Lực tác dụng lên thanh {name}",
    "table.analysis": "Phân tích",
    "c.name": "Tên",
    "c.kind": "Loại",
    "c.magnitude": "Độ lớn",
    "c.unit": "Đơn vị",
    "c.angle": "Góc (°)",
    "c.sense": "Chiều",
    "c.fx": "Fx (N)",
    "c.fy": "Fy (N)",
    "c.support": "Gối",
    "c.point": "Nút",
    "c.state": "Trạng thái",
    "c.force": "Lực (N)",
    "c.length": "Chiều dài (m)",
    "c.start": "Đầu",
    "c.end": "Cuối",
    "c.applied_by": "Tác dụng bởi",
    "kind.member": "Nội lực thanh",
    "kind.load": "Tải trọng",
    "kind.reaction": "Phản lực",
    "state.tension": "Kéo",
    "state.compression": "Nén",
    "state.zero": "Thanh 0",
    "sense.pull_toward": "kéo về phía {other}",
    "sense.push_away": "đẩy ra xa {other}",
    "sense.zero": "không",
    "dir.right": "sang phải",
    "dir.left": "sang trái",
    "dir.up": "lên trên",
    "dir.down": "xuống dưới",
    "balance.ok": "Cân bằng: ΣFx = {fx} N, ΣFy = {fy} N",
    "balance.bad": "KHÔNG cân bằng: ΣFx = {fx} N, ΣFy = {fy} N",
    "an.points": "Số nút (n)",
    "an.members": "Số thanh (m)",
    "an.reactions": "Số thành phần phản lực (r)",
    "an.equations": "Số phương trình (2n)",
    "an.unknowns": "Số ẩn (m + r)",
    "an.degree": "Bậc siêu tĩnh (m + r − 2n)",
    "an.mechanisms": "Số cơ cấu",
    "an.residual": "Sai số cân bằng lớn nhất (N)",
    "scene.member_force": "{name} = {value} N ({state})",
    "scene.at_end": "tại {point}",
    "issue.no_points": "Chưa có nút nào.",
    "issue.blank_id": "Dòng {row} của bảng '{table}' chưa có mã.",
    "issue.duplicate_id": "Mã '{id}' bị trùng trong bảng '{table}'.",
    "issue.point_missing_value": "Nút '{id}': bắt buộc có x và y.",
    "issue.no_members": "Chưa có thanh nào.",
    "issue.member_bad_point": "Thanh '{id}': không tìm thấy nút '{point}'.",
    "issue.member_same_point": "Thanh '{id}': nút đầu và nút cuối trùng nhau.",
    "issue.member_zero_length": "Thanh '{id}': chiều dài bằng 0 hoặc gần bằng 0.",
    "issue.member_bad_material": "Thanh '{id}': không tìm thấy vật liệu '{material}'.",
    "issue.member_duplicate": "Có hai thanh cùng nối nút {a} và {b}.",
    "issue.point_isolated": "Nút '{id}' không nối với thanh nào.",
    "issue.material_bad_value": "Vật liệu '{id}': A và E phải dương, khối lượng riêng không được âm.",
    "issue.load_bad_point": "Lực '{id}': không tìm thấy nút '{point}'.",
    "issue.load_not_number": "Lực '{id}': {column} = '{value}' không phải số hợp lệ.",
    "issue.no_supports": "Chưa có gối nào.",
    "issue.support_bad_point": "Gối '{id}': không tìm thấy nút '{point}'.",
    "issue.support_bad_type": "Gối '{id}': loại gối '{type}' không hợp lệ.",
    "issue.support_duplicate_point": "Có nhiều hơn một gối tại nút '{point}'.",
    "issue.points_coincident": "Nút '{a}' và '{b}' trùng nhau trong phạm vi {epsilon} m.",
    "issue.status_unstable_external": (
        "Các gối không ngăn được chuyển động cứng (các phản lực song song, đồng quy "
        "hoặc quá ít): còn {mechanisms} chuyển động tự do."
    ),
    "issue.status_unstable_internal": (
        "Giàn có {mechanisms} cơ cấu bên trong: một phần chưa được tam giác hóa "
        "hoặc bị rời."
    ),
    "issue.status_indeterminate": (
        "Siêu tĩnh (bậc {degree}): các phương trình nút không đủ để tìm hết nội lực "
        "thanh và {reactions} thành phần phản lực."
    ),
    "issue.ill_conditioned": "Cảnh báo: κ(A) = {kappa} vượt {limit}. Nghiệm không đáng tin cậy về mặt số.",
    "issue.stiffness_ill_conditioned": "Cảnh báo: κ(K_ff) = {kappa} vượt {limit}. Chuyển vị và nội lực có thể không chính xác.",
    "issue.verification_failed": "Kiểm tra cân bằng bằng số không đạt.",
    "issue.bad_verification_settings": "Dung sai kiểm chứng phải hữu hạn và không âm; giới hạn κ ≥ 1.",
    "issue.numerical_failure": "Không giải được hệ phương trình một cách tin cậy: {reason}.",
    "issue.bad_analysis_method": "Phương pháp phân tích phải là auto, equilibrium hoặc stiffness.",
    "tb.import_excel": "Nhập Excel",
    "tb.export_excel": "Xuất Excel",
    "tb.input_template": "Mẫu nhập liệu",
    "tb.validate": "Kiểm tra dữ liệu",
    "tb.tolerances": "Dung sai",
    "tb.manual": "So sánh tính tay",
    "tb.verification": "Kiểm chứng",
    "tb.results_tool": "Ứng suất / chuyển vị",
    "tb.force": "Bề rộng theo lực",
    "tb.results": "Kết quả",
    "tb.results_tip": "Ẩn / hiện bảng kết quả (R)",
    "val.title": "Kiểm tra dữ liệu",
    "val.pass": "ĐẠT: dữ liệu nhập hợp lệ. Tính ổn định được kiểm tra khi giải mô hình.",
}

EN.update(
    {
        "tw.tolerances_title": "Tolerances and method",
        "tw.results_title": "Stress, displacement, stiffness",
        "tw.method": "Analysis method",
        "tw.apply": "Apply",
        "tw.reference_input": "Reference input",
        "tw.comparison": "Comparison",
        "tw.add_reference": "Add reference",
        "tw.delete_row": "Delete row",
        "tw.manual_hint": (
            "kind: member/reaction · id: member/support ID · axis: blank (member) or x/y "
            "(reaction) · unit: N/kN · blank value = skipped. Press Apply to compare."
        ),
        "tw.settings_note": "manual_atol: 0.001 N = 0.000001 kN. Apply with the Apply button.",
        "tw.force_note": "Member width = 1.5 + 5.5·|N| / max|N| pixels.",
        "tw.stale": "Inputs changed. Previous verification is invalid.",
        "tw.reliable": "Reliable",
        "tw.import_error": "Import error",
        "tw.export_report": "Export report",
    }
)

VI.update(
    {
        "tw.tolerances_title": "Dung sai và phương pháp",
        "tw.results_title": "Ứng suất, chuyển vị, độ cứng",
        "tw.method": "Phương pháp phân tích",
        "tw.apply": "Áp dụng",
        "tw.reference_input": "Giá trị tham chiếu",
        "tw.comparison": "So sánh",
        "tw.add_reference": "Thêm giá trị tham chiếu",
        "tw.delete_row": "Xóa dòng",
        "tw.manual_hint": (
            "kind: member/reaction · id: mã thanh/gối · axis: để trống (thanh) hoặc x/y "
            "(phản lực) · unit: N/kN · để trống value = bỏ qua. Bấm Áp dụng để so sánh."
        ),
        "tw.settings_note": "manual_atol: 0.001 N = 0.000001 kN. Bấm Áp dụng để lưu.",
        "tw.force_note": "Bề rộng thanh = 1.5 + 5.5·|N| / max|N| (pixel).",
        "tw.stale": "Dữ liệu đã đổi. Kết quả kiểm chứng trước không còn hiệu lực.",
        "tw.reliable": "Đáng tin cậy",
        "tw.import_error": "Lỗi nhập tệp",
        "tw.export_report": "Xuất báo cáo",
        # tiêu đề / tên cột của các bảng kiểm chứng; nhãn nào không có ở đây thì giữ tiếng Anh
        "vt.Summary": "Tóm tắt",
        "vt.Residuals": "Sai số (residual)",
        "vt.External equilibrium": "Cân bằng ngoại lực",
        "vt.Matrix A and b": "Ma trận A và b",
        "vt.Manual comparison": "So sánh tính tay",
        "vt.Member stress": "Ứng suất thanh",
        "vt.Displacements": "Chuyển vị",
        "vt.Stiffness matrix": "Ma trận độ cứng",
        "vt.Metric": "Chỉ tiêu",
        "vt.Value": "Giá trị",
        "vt.Equation": "Phương trình",
        "vt.Normalized %": "Chuẩn hóa %",
        "vt.Limit (N)": "Giới hạn (N)",
        "vt.Limit": "Giới hạn",
        "vt.Status": "Trạng thái",
        "vt.Component": "Thành phần",
        "vt.Unit": "Đơn vị",
        "vt.Scale": "Thang",
        "vt.Kind": "Loại",
        "vt.ID": "Mã",
        "vt.Axis": "Trục",
        "vt.Calculated (N)": "Tính được (N)",
        "vt.Reference (N)": "Tham chiếu (N)",
        "vt.Error": "Lỗi",
        "vt.Length (m)": "Chiều dài (m)",
        "vt.State": "Trạng thái",
        "vt.Point": "Nút",
        "vt.Magnitude (m)": "Độ lớn (m)",
        "vt.Free DOF": "Bậc tự do chưa ràng buộc",
        "vt.Analysis method": "Phương pháp phân tích",
        "vt.Stiffness residual": "Sai số hệ độ cứng",
        "vt.Strain energy (J)": "Thế năng biến dạng (J)",
        "vt.Reliable": "Đáng tin cậy",
        "vt.Max |e| (N)": "Sai số |e| lớn nhất (N)",
        "vt.Residual rows": "Sai số từng dòng",
        "vt.Global error": "Sai số toàn cục",
        "vt.Manual": "Tính tay",
    }
)

TABLES = {"en": EN, "vi": VI}


class Translator:
    """t(key, **params) with English fallback."""

    def __init__(self, lang: str = "en"):
        self.lang = lang if lang in TABLES else "en"
        self._table = TABLES[self.lang]

    def __call__(self, key: str, **params) -> str:
        text = self._table.get(key) or EN.get(key) or key
        try:
            return text.format(**params) if params else text
        except (KeyError, IndexError):
            return text

    def has(self, key: str) -> bool:
        return key in EN

    def bundle(self) -> dict:
        """All strings of this language (for the web front end)."""
        return {**EN, **self._table}

    def issue(self, issue) -> str:
        params = dict(issue.params)
        if "table" in params:
            params["table"] = params["table"]
        return self(f"issue.{issue.code}", **params)
