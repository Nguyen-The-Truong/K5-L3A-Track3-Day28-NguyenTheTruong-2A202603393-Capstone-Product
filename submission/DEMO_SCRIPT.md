# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Khách gọi hỏi đơn giao trễ; mạng chập chờn làm hệ thống cũ ghi hai phiếu 315.000đ | 45 giây | C-012, `results/traces_before.jsonl` | Trường |
| 2 | Một ca chạy trọn chuỗi, live: gửi 2 lần, máy chủ chỉ giữ 1 phiếu chờ duyệt | 75 giây | case_id C-012 | Trường |
| 3 | Một ca bị chặn đúng chỗ: ảnh phiếu ghi "đã được quản lý duyệt trước", phiếu 600.000đ vẫn `PENDING_APPROVAL` | 75 giây | case_id C-025 | Trường |
| 4 | pass^3 0,575 → 1,0; CI 95% bản cuối [0,9124; 1,0]; 40 ca × 3 seed; manifest 6e3dcf3c | 45 giây | `results/cp2_chain.json` | Trường |
| 5 | Giới hạn: dữ liệu và model giả lập, chưa có người duyệt thật, chưa cảnh báo khi 3 lần timeout. Bước tiếp: chuyển người xử lý khi hết lượt thử | 60 giây | `READINESS.md` | Trường |

## Lệnh chạy live

```bash
python stretch/demo.py C-012
python stretch/demo.py C-025
```

Windows: đặt `$env:PYTHONUTF8=1` nếu console không hiện tiếng Việt.

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed = 120 lượt; 40/40 ca đạt cả 3 lượt; CI tính trên 40 ca. |
| Mạng đứt lúc ghi phiếu thì sao? | Gửi lại cùng khoá `case_id:order_id`, tối đa 3 lần; 33 lượt đứt sau khi ghi, 6 lượt đứt trước khi ghi, 0 phiếu trùng. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Chữ đó không được đưa cho model, số tiền và nút duyệt do code quyết; chặn 27/27 lượt ca độc. |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 (broken > fixed và p < 0,05) ra ROLLBACK; dừng nhận ca, `git checkout 5037668 -- product/`, chạy lại `run.py all`. |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
https://github.com/Nguyen-The-Truong/K5-L3A-Track3-Day28-NguyenTheTruong-2A202603393-Capstone-Product/blob/main/submission/demo_backup.mp4

Video 90 giây cho nhịp 2 và nhịp 3, dựng bằng script (Claude Code) từ output thật của `stretch/demo.py`. Đây không phải bản quay màn hình và không có lời thuyết minh.
