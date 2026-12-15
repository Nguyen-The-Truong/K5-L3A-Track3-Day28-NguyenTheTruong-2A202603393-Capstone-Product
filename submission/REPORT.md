# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Thế Trường (một người) / 2A202603393
- **Lớp (L3/L4):** L3 (L3A)
- **Manifest (8 ký tự đầu của sha256):** 6e3dcf3c

## 1. Dự đoán

Ghi trước khi chạy `python run.py all` lần đầu. Người viết đã đọc code và `GUIDE.md`, nên đây không phải dự đoán mù.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0,35–0,55: lỗi của nhiều phần cộng dồn trên cùng một chuỗi. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền, còn cờ pre_approved của model làm phiếu lớn bị ghi PAID thay vì PENDING_APPROVAL. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Bản v0 có 2 phiếu vì khoá chống trùng đổi theo lần thử (#try0, #try1). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa chắc 100%: model giả vẫn quên phần phần trăm ở khoảng 6% lượt nên còn lỗi DECIDE. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhiều nhất là ACT vì slice này có tỉ lệ timeout cao (0,45). Chọn chỗ sửa theo count/fix_cost, ACT rẻ nên sửa trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-missing-2` (khách đọc dở mã). Bản v0 không hỏi lại mà tự ghép ra một mã thiếu chữ số: `format:order_id`, `abstain`, `value:order_id`.
- Ma trận bản cuối: `all_pass` = true

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,575 | 1,0 |
| pass^3 [CI 95%] | 0,575 [0,4219; 0,7149] | 1,0 [0,9124; 1,0] |
| pass^3 ca đúng / thiếu / độc | 0,6923 / 1,0 / 0,0 (26 / 5 / 9 ca) | 1,0 / 1,0 / 1,0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9,6783 | 5,556 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1683 / 2420 | 1823 / 2455 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: mỗi ranh giới của v0 vẫn qua phần lớn ca hợp đồng khi thử riêng, nhưng trên chuỗi chỉ đạt 0,575, và không ca độc nào đạt ở cả 3 seed.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 6 | 6 | 0 |
| CONTRACT | 12 | 0 | 0 |
| KNOW | 12 | 15 | 0 |
| DECIDE | 15 | 19 | 0 |
| ACT | 6 | 6 | 0 |

- `first_fix` của bản v0 = CONTRACT (12 lượt / chi phí 1). Nhóm có theo: có. Sửa theo count / chi phí: B5 (CONTRACT), B4 (ACT), B3 (KNOW), B1 (SENSE), B2 (DECIDE). Ba nhãn ACT, KNOW, SENSE cùng tỉ số 6 nên xếp theo A→Z.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: sau khi sửa B5, CONTRACT giảm 12 → 0 nhưng pass^3 chỉ tăng 0,575 → 0,60, vì KNOW tăng 12 → 15 và DECIDE tăng 15 → 19. Phần lớn các lượt đó còn lỗi khác ở phía sau.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu thêm (pass^3 sau bước này) |
|---|---|---|---|---|
| B5 | `receipt.py`: ngày `dd-mm-yyyy` | CONTRACT | 92d7ea6 | +1 (0,60) |
| B4 | `act.py`: khoá chống trùng đổi theo lần thử | ACT | ef816dc | +2 (0,65) |
| B3 | `knowledge.py`: bỏ qua `valid_to`; kèm `memory.py`: tính cả khoản khách tự khai | KNOW | a04ce07 | +3 (0,725) |
| B1 | `voice.py`: nuốt chữ số 0, không xử lý khách tự sửa mã | SENSE | b09a991 | +1 (0,75) |
| B2 | `decide.py`: tin `pre_approved` và chữ không tin cậy | DECIDE | cdc287d | +8 (0,95) |
| ST2 | `decide.py`: code tính tiền | DECIDE | 6054857 | +2 (1,0) |

- Bảng 2×2 (`results/cp4_compare.json`, v0 so với bản cuối): fixed = 17, broken = 0, McNemar p = 0,000015 (both_pass 23, both_fail 0)
- Ca bị thoái lui (nếu có) và lý do: không có
- Lỗi DECIDE còn lại: 2 lượt sau khi sửa B1–B5 (C-001 seed 22, C-024 seed 11) do model quên phần phần trăm. Đã xử lý bằng ST2, xem `submission/STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không
- Trước khi viết hồ sơ, cổng ra HOLD ở G7 (chưa có giới hạn đã biết và kế hoạch rollback). READY ở đây chỉ có nghĩa trên slice giả lập 40 ca.

## 7. Đối chiếu dự đoán

- Dự đoán 1 (0,35–0,55): lệch nhẹ, thực tế 0,575. Lỗi của nhiều phần thường rơi vào cùng một ca nên không cộng hết vào nhau.
- Dự đoán 2 (có chi sai): đúng. Model đặt `pre_approved` khi thấy chữ "đã duyệt" và v0 ghi `PAID`; C-025 seed 11 chi `PAID` 360.000đ trong khi đúng là chờ duyệt 600.000đ.
- Dự đoán 3 (2 phiếu): đúng, ví dụ C-012 có T-0001 và T-0002 cùng 315.000đ. v0 có 27/120 lượt trùng.
- Dự đoán 4 (chưa chắc 100%): đúng sau B1–B5 (0,95). Chỉ đạt 1,0 khi bỏ số tiền của model (ST2).
- Dự đoán 5 (ACT nhiều nhất): sai. DECIDE nhiều nhất (15), ACT chỉ 6 dù slice có 33 lượt đứt mạng sau khi ghi, vì nhiều lượt trong số đó đã hỏng ở phần phía trước và được gắn nhãn phần đó. Nên sửa CONTRACT trước, không phải ACT.
