"""Công cụ mở trong cửa sổ riêng: mỗi tính năng là một nút trên thanh công cụ chính."""
from __future__ import annotations

from dataclasses import asdict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout,
                               QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton,
                               QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ..core.serialization import to_float, truss_to_dict
from ..core.validation import TrussValidator
from ..core.verification import VerificationSettings
from ..io.excel_reader import ExcelReader
from ..io.excel_writer import ExcelWriter
from ..presentation.force_plot import force_scene
from ..presentation.verification_panels import verification_tables
from .canvas import SceneCanvas

MANUAL_KEYS = ("kind", "id", "axis", "value", "unit")


def fill_table(widget, columns, rows) -> None:
    widget.setColumnCount(len(columns))
    widget.setHorizontalHeaderLabels([str(c) for c in columns])
    widget.setRowCount(len(rows))
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            if value is None:
                text = "N/A"
            elif isinstance(value, float):
                text = format(value, ".16g")
            else:
                text = str(value)
            widget.setItem(i, j, QTableWidgetItem(text))
    widget.resizeColumnsToContents()
    widget.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)


def read_only_table() -> QTableWidget:
    table = QTableWidget()
    table.setEditTriggers(QTableWidget.NoEditTriggers)
    return table


# ---- cửa sổ nền ---------------------------------------------------------------------


class ToolDialog(QDialog):
    """Cửa sổ không modal: tự cập nhật khi mô hình đổi, nạp lại ô nhập khi mở."""

    def __init__(self, controller, title: str, size=(900, 600), parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle(title)
        self.resize(*size)
        self.setWindowFlag(Qt.WindowMaximizeButtonHint, True)
        self.body = QVBoxLayout(self)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.body.addWidget(self.status)
        controller.changed.connect(self._on_changed)

    def _on_changed(self) -> None:
        if self.isVisible():
            self.refresh()

    def showEvent(self, event) -> None:
        self.reload_inputs()
        self.refresh()
        super().showEvent(event)

    def update_status(self) -> None:
        a, t = self.controller.analysis, self.controller.t
        self.status.setText("\n".join([t(f"status.{a.status.value}"), *map(t.issue, a.issues)]))

    def reload_inputs(self) -> None:
        """Nạp lại các ô nhập từ mô hình (ghi đè phần chưa Apply)."""

    def refresh(self) -> None:
        self.update_status()


# ---- các cửa sổ cụ thể ----------------------------------------------------------------


class ReportDialog(ToolDialog):
    """Một hoặc nhiều bảng báo cáo (chỉ đọc) lấy từ verification_tables."""

    def __init__(self, controller, title: str, keys: tuple, parent=None):
        super().__init__(controller, title, parent=parent)
        self.tabs = QTabWidget()
        self.body.addWidget(self.tabs)
        tables = verification_tables(controller.analysis, controller.lang)    
        self._widgets = {}
        for key in keys:
            widget = read_only_table()
            self.tabs.addTab(widget, tables[key].title)
            self._widgets[key] = widget

    def refresh(self) -> None:
        self.update_status()
        tables = verification_tables(self.controller.analysis, self.controller.lang) 
        for key, widget in self._widgets.items():
            fill_table(widget, tables[key].columns, tables[key].rows)


class SettingsDialog(ToolDialog):
    """Phương pháp giải + dung sai."""

    UNITS = {"residual_atol": "(N)", "manual_atol": "(N; 0.001 N = 1e-6 kN)", "moment_atol": "(N·m)"}

    def __init__(self, controller, parent=None):
        super().__init__(controller, controller.t("tw.tolerances_title"), (480, 430), parent)
        form = QFormLayout()
        self.method = QComboBox()
        self.method.addItems(["auto", "equilibrium", "stiffness"])
        form.addRow(controller.t("tw.method"), self.method)
        self.fields = {}
        for key in asdict(VerificationSettings()):
            field = QLineEdit()
            self.fields[key] = field
            form.addRow(f"{key} {self.UNITS.get(key, '')}".strip(), field)
        self.body.addLayout(form)
        apply = QPushButton(controller.t("tw.apply"))
        apply.clicked.connect(self.apply)
        self.body.addWidget(apply)
        self.body.addStretch(1)

    def reload_inputs(self) -> None:
        truss = self.controller.truss
        self.method.setCurrentText(truss.analysis_method)
        values = {**asdict(VerificationSettings()), **truss.verification_settings}
        for key, field in self.fields.items():
            field.setText(str(values[key]))

    def apply(self) -> None:
        try:
            settings = {key: to_float(field.text()) for key, field in self.fields.items()}
            VerificationSettings.from_dict(settings)
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, self.controller.t("ui.error"), str(exc))
            return
        self.controller.update_verification(
            self.controller.truss.manual, settings, self.method.currentText())


class ManualDialog(ToolDialog):
    """Nhập giá trị tham chiếu (tính tay) và xem kết quả so sánh."""

    def __init__(self, controller, parent=None):
        super().__init__(controller, controller.t("tb.manual"), (960, 640), parent)
        t = controller.t
        tabs = QTabWidget()
        self.body.addWidget(tabs)

        page = QWidget()
        lay = QVBoxLayout(page)
        hint = QLabel(t("tw.manual_hint"))
        hint.setWordWrap(True)
        lay.addWidget(hint)
        self.manual = QTableWidget(0, len(MANUAL_KEYS))
        self.manual.setHorizontalHeaderLabels(list(MANUAL_KEYS))
        lay.addWidget(self.manual)
        bar = QHBoxLayout()
        for text, callback in ((t("tw.add_reference"), self._add_row), (t("tw.delete_row"), self._delete_row),
                       (t("tw.apply"), self.apply)):
            button = QPushButton(text)
            button.clicked.connect(callback)
            bar.addWidget(button)
        lay.addLayout(bar)
        tabs.addTab(page, t("tw.reference_input"))

        self.result = read_only_table()
        tabs.addTab(self.result, t("tw.comparison"))

    def reload_inputs(self) -> None:
        rows = [[r.get(k) if r.get(k) is not None else "" for k in MANUAL_KEYS]
                for r in self.controller.truss.manual]
        fill_table(self.manual, list(MANUAL_KEYS), rows)

    def refresh(self) -> None:
        self.update_status()
        table = verification_tables(self.controller.analysis, self.controller.lang)["manual"] 
        fill_table(self.result, table.columns, table.rows)

    def _add_row(self) -> None:
        row = self.manual.rowCount()
        self.manual.insertRow(row)
        for col, value in enumerate(("member", "", "", "", "N")):
            self.manual.setItem(row, col, QTableWidgetItem(value))

    def _delete_row(self) -> None:
        self.manual.removeRow(self.manual.currentRow())

    def apply(self) -> None:
        manual = []
        for r in range(self.manual.rowCount()):
            record = {}
            for c, key in enumerate(MANUAL_KEYS):
                item = self.manual.item(r, c)
                record[key] = item.text().strip() if item else ""
            if any(record.values()):
                manual.append(record)
        self.controller.update_verification(manual, self.controller.truss.verification_settings)


class ForceDialog(ToolDialog):
    """Hình vẽ với bề rộng thanh theo lực: w = 1.5 + 5.5·|N|/max|N| (px)."""

    def __init__(self, controller, parent=None):
        super().__init__(controller, controller.t("tb.force"), (900, 600), parent)
        self.canvas = SceneCanvas()
        self.canvas.editable = False  # chỉ xem, không chuột phải / snap
        self.body.addWidget(QLabel(controller.t("tw.force_note")))
        self.body.addWidget(self.canvas, 1)

    def refresh(self) -> None:
        self.update_status()
        c = self.controller
        self.canvas.show_scene(force_scene(c.truss, c.analysis, c.lang))


# ---- thanh nút trên cửa sổ chính ---------------------------------------------------------


class ToolsBar(QWidget):
    """Hàng nút: thao tác file (làm ngay) + công cụ (mỗi nút mở một cửa sổ riêng)."""

    def __init__(self, main):
        super().__init__(main)
        self.main, self.controller = main, main.controller
        self._dialogs = {}
        self._labelled = []  # (nút, key dịch): chữ được đặt trong retranslate()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)

        def add(key, callback, tool=False):
            button = QPushButton()
            self._labelled.append((button, key))
            if tool:
                button.setProperty("tool", True)  # nút mở cửa sổ riêng: viền + chữ màu nhấn
            button.clicked.connect(lambda _=False: callback())
            row.addWidget(button)
            return button

        add("tb.import_excel", self.import_excel)
        self.export_button = add("tb.export_excel", self.export_excel)
        add("tb.input_template", self.export_template)
        add("tb.validate", self.validate)
        row.addSpacing(16)
        for text_key, tool_key in (("tb.tolerances", "tolerances"), ("tb.manual", "manual"),
                                   ("tb.verification", "verification"), ("tb.results_tool", "results"),
                                   ("tb.force", "force")):
            add(text_key, lambda k=tool_key: self.show_tool(k), tool=True)
        row.addSpacing(16)
        self.results_button = add("tb.results", self.main.toggle_results)
        self.results_button.setCheckable(True)
        self.results_button.setChecked(True)
        row.addStretch(1)
        self.controller.changed.connect(self._sync)
        self._sync()

    def _sync(self) -> None:
        self.export_button.setEnabled(self.controller.analysis.solved)
    
    def retranslate(self) -> None:
        t = self.controller.t
        for button, key in self._labelled:
            button.setText(t(key))
        self.results_button.setToolTip(t("tb.results_tip"))
        # các cửa sổ công cụ đang mở bị đóng; lần mở sau sẽ dựng lại bằng ngôn ngữ mới
        for dialog in self._dialogs.values():
            dialog.close()
            dialog.deleteLater()
        self._dialogs.clear()

    # ---- cửa sổ ----
    def _factories(self) -> dict:
        c, p = self.controller, self.main
        return {
            "tolerances": lambda: SettingsDialog(c, p),
            "manual": lambda: ManualDialog(c, p),
            "verification": lambda: ReportDialog(
                c, c.t("tb.verification"), ("summary", "residual", "balance", "matrix"), p),
            "results": lambda: ReportDialog(
                c, c.t("tw.results_title"), ("stress", "displacements", "stiffness"), p),
            "force": lambda: ForceDialog(c, p),
        }

    def show_tool(self, key: str) -> None:
        self.main.flush_edits()
        dialog = self._dialogs.get(key)
        if dialog is None:
            dialog = self._dialogs[key] = self._factories()[key]()
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    # ---- file ----
    def _guard(self, title: str, action) -> bool:
        try:
            action()
            return True
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self.main, title, str(exc))
            return False

    def _save_path(self, title: str, default: str) -> str:
        path, _ = QFileDialog.getSaveFileName(self.main, title, default, "Excel (*.xlsx)")
        return path if not path or path.lower().endswith(".xlsx") else path + ".xlsx"

    def import_excel(self) -> None:
        t = self.controller.t
        path, _ = QFileDialog.getOpenFileName(self.main, t("tb.import_excel"), "", "Excel (*.xlsx)")
        if not path:
            return
        holder = []
        if not self._guard(t("tw.import_error"), lambda: holder.append(ExcelReader().read(path))):
            return
        self.main._load_data(truss_to_dict(holder[0]), fit=True)
        for dialog in self._dialogs.values():
            dialog.reload_inputs()

    def export_excel(self) -> None:
        self.main.flush_edits()
        t = self.controller.t
        path = self._save_path(t("tw.export_report"), "truss_results.xlsx")
        if path:
            c = self.controller
            self._guard(t("ui.error"), lambda: ExcelWriter().write_results(c.truss, c.analysis, path))

    def export_template(self) -> None:
        self.main.flush_edits()
        t = self.controller.t
        path = self._save_path(t("tb.input_template"), "truss_input.xlsx")
        if path:
            self._guard(t("ui.error"), lambda: ExcelWriter().write_input(self.controller.truss, path))

    def validate(self) -> None:
        self.main.flush_edits()
        t = self.controller.t
        issues = TrussValidator().validate(self.controller.truss)
        QMessageBox.information(
            self.main, t("val.title"),
            "\n".join(t.issue(i) for i in issues) or t("val.pass"))