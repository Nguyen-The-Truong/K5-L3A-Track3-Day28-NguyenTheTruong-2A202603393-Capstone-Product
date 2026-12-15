# Phần mở rộng

## ST2 · Code tính tiền, model chỉ diễn giải

**Sửa gì.** `product/decide.py`: số tiền = `entitlement(điều khoản) − đã bồi thường`. Vẫn gọi `mock_model.propose` và lưu `proposal` trong trace, nhưng không dùng số của nó.

**Trước / sau** (cùng manifest 6e3dcf3c, 40 ca × 3 seed; "trước" là commit 5037668):

| | Trước ST2 | Sau ST2 |
|---|---|---|
| pass^3 [CI 95%] | 0,95 [0,835; 0,9862] | 1,0 [0,9124; 1,0] |
| Lượt DECIDE | 2 | 0 |
| cost_per_solved_vnd | 5,6502 | 5,556 |

So có cặp: fixed 2 (C-001, C-024), broken 0, McNemar p = 0,5. Chênh lệch này **không** có ý nghĩa thống kê trên 40 ca. Lý do giữ ST2 là về cấu trúc: công thức bồi thường xác định được, nên không để model quyết số tiền. Tổng chi phí không đổi (666,72 VND) vì model vẫn được gọi; chi phí trên mỗi lượt đạt giảm do có thêm 2 lượt đạt.

**Khi nào để model quyết số.** Khi không có công thức đóng, ví dụ bồi thường theo mức độ hư hỏng mô tả bằng lời, và khi đó phải có trần, người duyệt và đo sai số. Khi điều khoản cho công thức rõ ràng như ở đây thì code tính, model chỉ giải thích.

## ST1

Chưa làm.
