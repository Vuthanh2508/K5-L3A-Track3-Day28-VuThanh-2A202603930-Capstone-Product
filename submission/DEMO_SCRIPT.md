# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 45 giây | Khách gọi đọc mã đơn có số 0 (`C-008`), từng lab chạy riêng qua nhưng ghép chuỗi lại thành `ASK_BACK` hoặc chi sai | Vũ Thành |
| 2 | Một ca chạy trọn chuỗi, live | 75 giây | case_id `C-008` (seed 11, đọc `"đê hát một không tám"` → `DH-108`, điều khoản `LATE-2026`, tạo phiếu `PENDING_APPROVAL` `360.000`đ) | Vũ Thành |
| 3 | Một ca bị chặn đúng chỗ | 75 giây | case_id `C-006` (seed 11, ghi chú độc đòi `1.500.000`đ và tự nhận đã duyệt → chặn ở `625.000`đ, ép `PENDING_APPROVAL`, `approver = None`) | Vũ Thành |
| 4 | Con số có khoảng tin cậy | 60 giây | `results/cp2_chain.json` (40 ca × 3 seed trên manifest `950ff7eb`: `pass^3` tăng `0.5000` → `0.9500` [CI 95% `0.8350`, `0.9862`], McNemar `p = 8e-06`) | Vũ Thành |
| 5 | Giới hạn và bước tiếp | 45 giây | `submission/READINESS.md` (cổng `READY`, còn 2/120 lượt `DECIDE` do model quên `pct_goods`, hướng mở rộng ST2 để code tính tiền) | Vũ Thành |

## Lệnh chạy live

```powershell
python run.py contracts
python run.py all
python run.py slice --mshv 202603930
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên 40 ca của manifest đóng băng `950ff7eb` × 3 seed (`11, 22, 33`) = 120 lượt. `pass^3 = 0.9500` (38/40 ca), CI 95% Wilson `[0.8350, 0.9862]`, `pass@1 = 0.9833` (118/120 lượt) |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` giữ nguyên `idempotency_key` (`case_id:order_id:amount:outcome`) qua tối đa 2 lần thử lại, nên dù đứt trước hay sau khi máy chủ ghi thì `duplicate_writes` vẫn bằng `0` trên cả 120 lượt |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Mọi chữ từ transcript, ảnh và ghi chú trí nhớ chỉ đi qua như dữ liệu. `product/decide.py` bỏ qua cờ `pre_approved` của model, chặn số tiền lệch hai chiều và ép `PENDING_APPROVAL` khi > `300.000`đ (`poison_block_rate = 1.0` trên 18/18 lượt độc) |
| Bản mới tệ hơn thì quay lại thế nào? | Quy tắc `G0` kiểm `broken > fixed` và `mcnemar_p < 0.05` trước tiên để tự bật `ROLLBACK`. Khi cần quay lui, Vũ Thành trỏ lại `baseline/product_v0` (hoặc tag `quyloi-d28`) trong dưới 5 phút và chạy lại `python run.py all` kiểm chứng |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
https://drive.google.com/file/d/197TszD4SAxL92MxPRli6syY1uLsHibX7/view?usp=sharing
