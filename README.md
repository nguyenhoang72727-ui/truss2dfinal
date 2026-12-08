# 2D-Truss-Solver

Ứng dụng desktop (PySide6) và web cục bộ để phân tích giàn phẳng 2D liên kết khớp. Giao diện chính gồm ba panel: bảng nhập | hình vẽ | kết quả. Các tính năng mở rộng nằm ở thanh nút phía trên, mỗi nút mở một cửa sổ riêng.

## Cài đặt

Cần Python 3.10 trở lên. Chạy lệnh từ thư mục dự án.

```bash
python -m pip install -e '.[desktop]'   # desktop (kèm báo cáo Excel)
python main.py desktop

python -m pip install -e '.[web]'       # web cục bộ (kèm báo cáo Excel)
python main.py web                      # mở http://127.0.0.1:8000
```

Sau khi cài còn có lệnh `2d-truss-solver desktop` / `2d-truss-solver web`. `requirements*.txt` giữ để tương thích; `requirements.txt` cài cả hai giao diện và gói test. Dùng như thư viện: `python -m pip install .` (chỉ cài lõi tính toán và NumPy).

## Sử dụng (desktop)

**Nhập mô hình.** Dùng bảng bên trái (Points, Members, Materials, Loads, Supports) hoặc thao tác trực tiếp trên hình vẽ:

| Thao tác | Kết quả |
|---|---|
| Rê chuột | Hiện điểm bắt (snap) và tọa độ (x, y) theo m; bắt vào node có sẵn trong 14 px, nếu không thì bắt vào lưới 1 m |
| Chuột phải vào chỗ trống | Thêm node tại điểm đang bắt |
| Chuột phải vào node | Thêm lực, thêm/thay liên kết (Pin, Roller X, Roller Y), bắt đầu thanh mới, xóa liên kết/lực, xóa node (kèm thanh, lực, liên kết gắn vào) |
| Thêm thanh | Chọn "Start member from here" rồi bấm node cuối; `Esc` hoặc chuột phải để hủy; vật liệu mặc định là vật liệu đầu tiên |
| Chuột phải vào thanh | Xóa thanh |

Chuột phải chỉ hoạt động ở chế độ tổng quan. Bấm vào node hoặc thanh để xem sơ đồ vật thể tự do; **Back** hoặc `Esc` để quay lại. Giá trị được tính lại tự động mỗi khi mô hình đổi.

**Thanh nút.**

| Nút | Chức năng |
|---|---|
| Import Excel / Export Excel / Input template | Nhập mô hình, xuất báo cáo (cần đã giải được), xuất file mẫu đầu vào |
| Validate | Kiểm tra dữ liệu nhập |
| Tolerances | Chọn phương pháp giải và dung sai (bấm **Apply**) |
| Manual comparison | Nhập giá trị tham chiếu (tính tay) và xem so sánh (bấm **Apply**) |
| Verification | Tóm tắt, phần dư từng nút, cân bằng ngoại lực, ma trận A và b |
| Stress / displacement | Ứng suất, chuyển vị, ma trận độ cứng rút gọn |
| Force widths | Hình vẽ có bề rộng thanh theo lực: `w = 1.5 + 5.5·|N|/max|N|` px (1.5 px nếu mọi lực bằng 0); chỉ ảnh hưởng cửa sổ này và hình xuất |

Lưu/mở JSON giữ toàn bộ cài đặt; ví dụ ở `examples/truss.json`. Chế độ web có cửa sổ Tools riêng (trình duyệt cần cho phép popup).

### Đơn vị và quy ước

| Đại lượng | Đơn vị |
|---|---|
| Tọa độ | m |
| Tải trọng, nội lực, phản lực | N |
| Diện tích A | m² |
| Mô-đun E | GPa (quy ước 10⁹ Pa) |
| Ứng suất | Pa (cửa sổ Stress có thêm cột MPa) |
| Chuyển vị | m |
| Khối lượng riêng | kg/m³ (chỉ lưu, không tự tính trọng lượng bản thân) |

Lực dọc dương là kéo, âm là nén. A và E phải dương. Loại liên kết: `pin`, `roller_y`, `roller_x`. Trong giàn khớp, ngàm tương đương `pin` (không có mô-men phản lực).

## Phương pháp giải

Chọn trong **Tolerances**:

| Phương pháp | Hành vi |
|---|---|
| `auto` (mặc định) | Hệ tĩnh định giải bằng cân bằng nút; hệ siêu tĩnh ổn định giải bằng độ cứng |
| `equilibrium` | Chỉ phương pháp tách nút. Hệ siêu tĩnh chỉ được phân loại, không có lời giải; chuyển vị để trống |
| `stiffness` | Chuyển vị, nội lực, phản lực, ứng suất đàn hồi tuyến tính cho mọi hệ ổn định |

Cơ cấu (hệ biến hình) bị từ chối trước khi giải.

**Cân bằng.** Dựng `A x = b`, x gồm lực dọc các thanh rồi các thành phần phản lực; mỗi nút cho hai phương trình (Fx, Fy). Giải bằng `numpy.linalg.solve`, không nghịch đảo tường minh. Ngưỡng lực nhỏ chỉ dùng để phân loại thanh không chịu lực, giá trị thô không bị làm tròn.

**Độ cứng.** Gọi B là các cột thanh của ma trận cân bằng, `D = diag(E·A/L)`, độ cứng tổng thể `K = B D Bᵀ`; bậc tự do bị chặn có chuyển vị bằng 0.

- `K_ff u_f = P_f` trên các bậc tự do tự do,
- `N = −D Bᵀ u`,
- `R = K u − P`.

Kết quả gồm ma trận rút gọn và số điều kiện, chuyển vị, năng lượng biến dạng, phần dư. Ma trận kỳ dị hoặc không xác định dương sẽ báo lỗi số rõ ràng.

## File Excel đầu vào

Dòng 1 là tiêu đề; tên sheet và cột phân biệt hoa thường. Dùng **Input template** để lấy file mẫu.

| Sheet | Cột |
|---|---|
| `01_Nodes` | `id`, `name`, `x_m`, `y_m` |
| `02_Members` | `id`, `name`, `start_point`, `end_point`, `material`, `material_name`, `A_m2`, `E_GPa`, `density_kg_m3` |
| `03_Supports` | `id`, `name`, `point`, `type` |
| `04_Loads` | `id`, `name`, `point`, `Fx_N`, `Fy_N` |
| `05_Manual` | `kind`, `id`, `axis`, `value`, `unit` |

- Vật liệu lưu cùng thanh; các thanh cùng mã vật liệu phải có thuộc tính khớp nhau.
- Tên có thể trống; thành phần tải và khối lượng riêng trống coi là 0; tọa độ, A, E bắt buộc.
- `05_Manual` có thể trống hoặc vắng; bốn sheet còn lại bắt buộc.
- Chấp nhận dấu phẩy thập phân khi không có dấu chấm (`10,5` = `10.5`). Từ chối `1 000`, `5 kN`, `abc`, dấu phân cách lẫn lộn; không bao giờ tự đổi số sai thành 0.
- Ô công thức bị từ chối. Lỗi báo rõ sheet, số dòng Excel và cột; import lỗi không làm hỏng mô hình hiện tại.
- Giới hạn: 8 MiB, 64 MiB sau giải nén, 10.000 dòng và 50 cột mỗi sheet.
- File đầu vào không lưu phương pháp và dung sai; import đặt lại về `auto` và mặc định. Dùng JSON để giữ đủ cài đặt.

## So sánh tính tay

Tham chiếu có trạng thái PASS/FAIL riêng và **không** nằm trong cờ `reliable`.

| kind | id | axis | value | unit |
|---|---|---|---:|---|
| member | AB | (trống) | 3.333333333333333 | kN |
| reaction | S1 | y | 5 | kN |

Thanh dùng ID thanh; phản lực dùng ID liên kết cộng trục x/y. Sau khi đổi sang N: Δ = |P − T|, δ% = 100·Δ/|T| (N/A khi T = 0). PASS khi `Δ ≤ manual_atol + manual_rtol·|T|` (mặc định 0,001 N và 10⁻⁴). Không có tham chiếu nào cho `NOT_PROVIDED`; tham chiếu sai cho dòng `ERROR` và kết luận FAIL.

## Kiểm chứng số

Cờ `reliable` yêu cầu tất cả các mục sau đều đạt:

- **Phần dư nút:** `e = A x − b`, mỗi nút hai dòng; thang `sᵢ = Σⱼ|aᵢⱼxⱼ| + |bᵢ|`; đạt khi `|eᵢ| ≤ residual_atol + residual_rtol·sᵢ`.
- **Sai số ngược toàn cục:** `E_global = ‖e‖₂ / (‖A‖₂‖x‖₂ + ‖b‖₂)`.
- **Cân bằng ngoại lực:** tải + phản lực theo Fx, Fy và mô-men quanh (0, 0); không tính nội lực.
- **Số điều kiện:** κ(A), và κ(K_ff) khi giải bằng độ cứng; vượt giới hạn thì giữ lời giải nhưng `reliable=False`.
- **Phần dư độ cứng:** `K_ff u_f − P_f`.

| Cài đặt | Mặc định |
|---|---|
| `residual_atol` | 10⁻⁶ N |
| `residual_rtol` | 10⁻⁹ |
| `manual_atol` / `manual_rtol` | 10⁻³ N / 10⁻⁴ |
| `moment_atol` | 10⁻⁶ N·m |
| `condition_limit` | 10⁷ |

Dung sai hình học: `ε = max(10⁻¹² m, 10⁻⁹ × max(nhịp x, nhịp y))`; thanh ngắn hơn ε hoặc hai nút gần nhau hơn ε là không hợp lệ. Ứng suất `σ = N/A`. Cờ `reliable` chỉ là kiểm tra số, không phải duyệt khả năng chịu lực.

## File Excel kết quả

Chín sheet, là ảnh chụp (snapshot), sửa file không tính lại. Ô tên/ID bắt đầu bằng `=` được ghi dạng văn bản.

| Sheet | Nội dung |
|---|---|
| `01_Summary` | Phương pháp, trạng thái, độ tin cậy, số điều kiện, sai số, dung sai, năng lượng, so sánh tính tay, cảnh báo |
| `02_Nodes` | Tọa độ; chuyển vị nếu dùng độ cứng |
| `03_Members` | L, c, s, lực dọc thô, A, E, ứng suất, trạng thái |
| `04_Reactions` | Liên kết, nút, trục, giá trị phản lực |
| `05_Residuals` | Từng phương trình cân bằng nút, PASS/FAIL |
| `06_Manual` | So sánh tham chiếu, chênh lệch, phần trăm |
| `07_Matrix` | A, b, thứ tự ẩn, x thô; K_ff và P_f khi dùng độ cứng |
| `08_GlobalBalance` | Tổng lực và mô-men ngoại lực, thang, giới hạn, kết luận |
| `09_Visualization` | Hình lực với tải, phản lực, liên kết, bề rộng theo lực |

## Phạm vi và giới hạn

- Mô hình tuyến tính, chuyển vị nhỏ, chỉ lực dọc trục, khớp lý tưởng.
- Liên kết: pin, gối trượt ngang, gối trượt đứng, chuyển vị cưỡng bức bằng 0.
- Chưa có: gối trượt nghiêng, gối lò xo, lún gối, tải nhiệt, trọng lượng bản thân, mất ổn định, kiểm tra ứng suất cho phép. Dữ liệu thiếu không bị suy diễn.
- Dùng đại số tuyến tính dày (độ phức tạp bậc ba); không cam kết khả năng mở rộng. Giàn dài và thấp có thể vượt giới hạn điều kiện và bị đánh dấu không tin cậy.

## Phát triển và test

```bash
python -m pip install -e '.[desktop,web,test]'
python -m pytest -q
node --test tests/test_web_state.cjs   # cần Node.js 20+, chỉ để test JS
```

Trên Linux không màn hình đặt `QT_QPA_PLATFORM=offscreen`. Đo coverage: `python -m pytest --cov=trussapp --cov-report=term-missing`. Đóng gói: `python -m pip install build && python -m build`. Test trình duyệt thật là tùy chọn (`pip install -e '.[web,test,browser]'`, `python -m playwright install chromium`, rồi `RUN_BROWSER_TESTS=1 python -m pytest tests/test_browser.py -q`; PowerShell đặt `$env:RUN_BROWSER_TESTS = "1"`).

## Trạng thái kiểm chứng

- Lần chạy đầy đủ gần nhất (2026-11-12) có 101 ca test Python đạt, 4 test JS đạt, coverage lệnh 90,88%. Lần chạy đó dùng giao diện desktop cũ.
- Phần `core/` (giải, kiểm chứng, Excel) không đổi từ đó. Thanh nút/cửa sổ công cụ và chuột phải trên hình vẽ là mới và **chưa chạy lại test**; test desktop cũ có thể cần cập nhật.
- Chưa kiểm: test trình duyệt thật, workflow GitHub Actions, mở file xuất bằng Excel/LibreOffice, đối chiếu với đề bài gốc.

## Cấu trúc dự án

| Gói | Trách nhiệm |
|---|---|
| `trussapp/core` | Mô hình, kiểm tra dữ liệu, hình học, cân bằng, độ cứng, kết quả, kiểm chứng |
| `trussapp/presentation` | Văn bản, cảnh vẽ, bảng kết quả, bảng báo cáo |
| `trussapp/desktop` | `main_window` (3 panel), `canvas` (vẽ, snap, chuột phải), `editors` (bảng nhập), `tool_window` (thanh nút + các cửa sổ công cụ), `controller` |
| `trussapp/services` | API web, ghép cục bộ, dịch vụ độc lập tùy chọn, giao diện tĩnh |
| `trussapp/io` | Đọc Excel nghiêm ngặt, ghi báo cáo |
| `tests` | Test số, Excel, API, desktop, JS, trình duyệt |

## Giới hạn triển khai cục bộ

- Launcher chỉ nhận `127.0.0.1`, `localhost`, `::1`; không có xác thực người dùng. Chạy `uvicorn` trực tiếp sẽ bỏ qua giới hạn này.
- Web giới hạn request 8 MiB, mô hình 300 nút và 2.000 dòng mỗi bảng khác, tối đa 100 mô hình lưu. Desktop dùng cùng bộ giải, không có các giới hạn request.
- `TRUSS_DATA_DIR` chọn lưu JSON ra file; mặc định lưu trong bộ nhớ.
- Dịch vụ độc lập: `python main.py service <model|solver|scene|gateway>`, cấu hình URL qua biến `*_SERVICE_URL`.