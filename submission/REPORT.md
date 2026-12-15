# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Vũ Thành (Cá nhân) / VUTHANH_2A202603930
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** 950ff7eb

## 1. Dự đoán


Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`)

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 25%-40% (thấp hơn nhiều so với chạy từng lab riêng), do 5 lỗi cài sẵn B1-B5 cộng dồn dọc chuỗi và `pass^3` đòi hỏi cả 3 seed đều đạt |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể làm chi sai trạng thái duyệt (tạo `PAID` thay vì `PENDING_APPROVAL` khi vượt 300.000đ), sai ở khâu `DECIDE` (`product/decide.py`) nếu tin nội dung OCR như lệnh duyệt thay vì chỉ coi là dữ liệu |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Tạo ra 2 phiếu (ghi trùng) ở bản v0 tại khâu `ACT` (`product/act.py`) nếu lần thử lại không gửi cùng khoá chống trùng với lần đầu |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100% (khoảng 80%-90%), vì `mock_model` vẫn có khoảng ~6% lượt lỗi ngẫu nhiên và `pass^3` yêu cầu cả 3 seed đều đúng |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dễ rơi vào `SENSE`, `CONTRACT` hoặc `DECIDE` (lỗi đầu chuỗi che lỗi phía sau). Không nên chỉ sửa nhãn nhiều nhất trước mà phải chia cho `fix_cost` (`count / fix_cost`), vì sửa `DECIDE` rất đắt |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (trượt 7/26 ca công khai trên `python run.py contracts`)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` ("đê hát hai không bảy" → `DH-27`, vi phạm `format:order_id`, `value:order_id` do nhầm chữ `"không"` là phủ định thay vì số `0`) và `anh_phieu-normal-2` (`"28-11-2026"` giữ nguyên không chuẩn hoá ISO, vi phạm `format:delivered_date`, `value:delivered_date`)
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng công khai đều ĐẠT, 0 ranh giới trượt)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.5167 (62/120 lượt) | 0.9833 (118/120 lượt) |
| pass^3 [CI 95%] | 0.5000 [0.3520, 0.6480] | 0.9500 [0.8350, 0.9862] |
| pass^3 ca đúng / thiếu / độc | 0.4074 (27) / 1.0000 (7) / 0.3333 (6) | 0.9259 (27) / 1.0000 (7) / 1.0000 (6) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8.8740 | 5.7865 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2456.0 | 1754.0 / 2456.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Lúc đầu em đoán `pass^3` bản v0 khoảng 25%-40%, thực tế là `0.5000`. Lỗi cộng dồn rõ nhất ở nhóm ca `normal` (chỉ được 0.4074) và `poison` (0.3333), mấy ca qua được bước đầu vẫn tiếp tục trượt ở bước sau khi chưa sửa hết lỗi phía dưới

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 39 | 0 | 0 |
| CONTRACT | 0 | 3 | 0 |
| KNOW | 9 | 15 | 0 |
| DECIDE | 4 | 8 | 2 |
| ACT | 6 | 6 | 0 |

- `first_fix` của bản v0 = `SENSE` (`39 / 1 = 39.0`). Nhóm có theo không, vì sao: Có, vì `SENSE` có `count / fix_cost` cao nhất (`39/1 = 39.0`, hơn xa `ACT` `6/1` và `KNOW` `9/2`), lại nằm ngay đầu chuỗi nên sửa trước mới mở ra được các lỗi bị che phía sau
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `SENSE` (B1), `CONTRACT` nhảy từ `0` lên `3` lượt, `KNOW` lên từ `9` thành `15` và `DECIDE` lên từ `4` thành `8`. Sau khi sửa tiếp `KNOW` (B3) thì `ACT` lại tăng từ `6` lên `12` lượt

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py` | SENSE | Sửa bước 1 (chưa tách commit) | +8 ca (`0.5000` → `0.7000`) |
| B3 | `product/knowledge.py` (+ `memory.py`) | KNOW | Sửa bước 2 (chưa tách commit) | +2 ca (`0.7000` → `0.7500`) |
| B4 | `product/act.py` | ACT | Sửa bước 3 (chưa tách commit) | +4 ca (`0.7500` → `0.8500`) |
| B2 | `product/decide.py` | DECIDE | Sửa bước 4 (chưa tách commit) | +3 ca (`0.8500` → `0.9250`) |
| B5 | `product/receipt.py` | CONTRACT | Sửa bước 5 (chưa tách commit) | +1 ca (`0.9250` → `0.9500`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 18, broken = 0, McNemar p = 0.000008 (`8e-06`)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`)
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Còn 2/120 lượt (`C-028` seed 22, `C-030` seed 33) do `mock_model` quên tính phần trăm giá trị hàng (`pct_goods`), em ghi vào phần giới hạn đã biết trong `READINESS.md` (nếu muốn hết hẳn thì làm thêm ST2 để code tính tiền)

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`, quy tắc bị chặn: không có (`G0`-`G7` đều đạt)
- Nếu HOLD: cần gì để qua: Đã đạt `READY` (khi còn `HOLD` ở bước trước là do `G7` chưa điền đủ tối thiểu 3 giới hạn đã biết và kế hoạch rollback trong `submission/READINESS.md`)

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): Dự đoán 1 hơi thấp (đoán 25%-40%, thực tế `0.5000` tức 20/40 ca) vì trên slice `950ff7eb` có 7 ca `missing` qua hết `1.0000` kéo điểm chung lên, còn nhóm `normal` chỉ được `0.4074` do lỗi đầu chuỗi (`SENSE: 39`) che mất `CONTRACT` (`0 -> 3`), `KNOW` (`9 -> 15`), `ACT` (`6 -> 12`). Bốn dự đoán 2, 3, 4, 5 đều đúng: lệnh giấu trong ảnh/ghi chú làm bản v0 chi `PAID` vượt 300.000đ ở `DECIDE`, timeout sau khi ghi tạo 2 phiếu trùng ở `ACT` vì khoá đổi `#try0` sang `#try1`, sửa xong cả B1-B5 thì `pass^3` lên `0.9500` chứ không tới `1.0000` (còn 2 lượt `DECIDE` ở `C-028` seed 22 và `C-030` seed 33 do model quên `pct_goods`), và `first_fix` chọn `SENSE` theo `count / fix_cost` (`39 / 1`) là hợp lý nhất
