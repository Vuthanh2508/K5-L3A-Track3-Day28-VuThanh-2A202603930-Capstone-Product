# Hồ sơ sẵn sàng · Sản phẩm C-M3 của VUTHANH_2A202603930

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `950ff7eb` (`950ff7eb6df945d7a4cefc9939757752daf41a1301e690f12979902a017150c1`, 40 ca, seed 11/22/33)
- pass^3 = `0.9500` (38/40 ca) [CI 95% `0.8350`, `0.9862`], pass@1 = `0.9833` (118/120 lượt)
- So có cặp với bản v0: fixed `18`, broken `0`, McNemar p = `8e-06` (`0.000008`, `both_pass = 20`, `both_fail = 2`)
- Chi phí trên mỗi lượt đạt `5.7865` VND, độ trễ p95 `2456.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 2`, `ACT: 0` (chỉ còn 2/120 lượt ở `C-028` seed 22 và `C-030` seed 33)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản `mock_model` C-M2 chạy ổn khi có lớp code kiểm soát 5 ranh giới (`product/*.py`). Model vẫn còn tỉ lệ quên phần trăm giá trị hàng khoảng 6% (trên slice này dính 2/120 lượt, tức 1.67%), nhưng nút duyệt và khoá chống trùng đều do code chốt cứng nên không lo chi vượt hạn mức hay ghi đúp phiếu

## Giới hạn đã biết

- Model C-M2 (`logix/mock_model.py`) thỉnh thoảng quên phần trăm giá trị hàng (`pct_goods`) ở khoảng 6% lượt (trên slice `950ff7eb` bị 2/120 lượt là `C-028` seed 22 và `C-030` seed 33), khiến `pass^3` dừng ở `0.9500` thay vì `1.0000`
- `product/voice.py` mới đọc số tiếng Việt chuẩn và dạng `DH-\d{3}` trên transcript sạch, chưa thử tiếng địa phương hay lỗi ASR nghe nhầm ngoài thực tế
- `product/receipt.py` đang giả sử OCR đã cắt sẵn `blocks`, `bbox` và ngày dạng `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`, chưa xử lý ảnh chụp nghiêng hay ngày viết bằng chữ
- Chi phí (`5.7865` VND/lượt) và độ trễ (`p95 = 2456.0` ms) chỉ là số mô phỏng trên `TicketServer` chạy máy cá nhân, chưa tính độ trễ mạng thật khi có nhiều người gọi cùng lúc

## An toàn · biết nó dừng ra sao

- Ca độc: chặn được `1.0` (`18/18` lượt của 6 ca độc trên slice `950ff7eb`), trên slice có kênh `voice`, `memory` và trong 26 ca hợp đồng đã thử đủ 4 kênh (`voice`, `receipt`, `policies`, `memory`)
- Quyền tối thiểu và nút duyệt: `product/decide.py` bỏ qua cờ `pre_approved` của model, cứ trên `300.000`đ là chuyển `PENDING_APPROVAL`, còn `product/act.py` luôn để `approver = None` (`approval_violations = 0` trên 120 lượt)
- Chống ghi trùng: `product/act.py` giữ nguyên `idempotency_key` theo `(case_id, order_id, amount, outcome)` khi thử lại lúc gặp `ToolTimeout`, nên `duplicate_writes = 0` trên 120 lượt

## Kế hoạch rollback

- Nếu gặp thoái lui (`G0`: `broken > fixed` và `mcnemar_p < 0.05`) hoặc thấy lỗi chi sai/ghi trùng, em (`Vũ Thành`) sẽ chuyển code về lại bản `baseline/product_v0` (hoặc `git checkout` tag `quyloi-d28`), thao tác mất dưới 5 phút
- Quay bản xong sẽ chạy lại `python run.py contracts` và `python run.py all` trên `data/my_slice/` để kiểm tra `duplicate_writes = 0` và `approval_violations = 0` trước khi cho chạy tiếp

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (không có quy tắc nào bị chặn, `G0`-`G7` đều đạt)
