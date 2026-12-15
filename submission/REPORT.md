# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** VuThanh (Cá nhân) / VUTHANH_2A202603930
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** 950ff7eb

## 1. Dự đoán


Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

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
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.5167 (62/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0.5000 [0.3520, 0.6480] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.4074 (27) / 1.0000 (7) / 0.3333 (6) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8.8740 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2456.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 39 | _(điền)_ | _(điền)_ |
| CONTRACT | 0 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 4 | _(điền)_ | _(điền)_ |
| ACT | 6 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `SENSE` (`39 / 1 = 39.0`). Nhóm có theo không, vì sao: Có — `SENSE` có tỷ số `count / fix_cost` cao nhất (`39/1 = 39.0`, bỏ xa `ACT` `6/1 = 6.0` và `KNOW` `9/2 = 4.5`) và nằm đầu chuỗi nên sửa trước sẽ bỏ lớp che để lộ lỗi ở các khâu sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_, quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
