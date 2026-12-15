# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 2A202603393

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = 6e3dcf3c89f5e9660bb38049cb3fc72ab3bfc7060c5669f4d25abb0f5c4c5ae9 (40 ca, seed 11/22/33)
- pass^3 = 1,0 (40/40 ca) [CI 95% 0,9124 đến 1,0], pass@1 = 1,0 (120/120 lượt)
- So có cặp với bản v0 (pass^3 v0 = 0,575 [0,4219 đến 0,7149]): fixed 17, broken 0, McNemar p = 0,000015
- Chi phí trên mỗi lượt đạt 5,556 VND (v0: 9,6783); độ trễ p95 2455 ms (mô phỏng; v0: 2420 ms)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 (bản v0: 0 / 6 / 12 / 12 / 15 / 6)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): bài cá nhân này không mang sang bảng C-M2 riêng; model là `logix/mock_model.py` đứng thay. Model này quên phần phần trăm ở khoảng 6% lượt, làm 2/120 lượt sai (trong đó C-024 seed 11 chi thẳng 60.000đ cho ca phải chờ duyệt 510.000đ). Vì vậy bản đưa vào để code tính tiền (ST2), model chỉ còn diễn giải.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Chỉ đo trên 40 ca giả lập: cận dưới CI 95% của pass^3 là 0,9124, không phải bằng chứng sản phẩm đúng 100%.
- Đầu vào là transcript và OCR đã tách khối; chưa thử âm thanh, ảnh chụp thật. Giọng nói chỉ hiểu mã viết `DH-xxx` hoặc đọc "đê hát" từng chữ số; đọc kiểu "hai trăm linh bảy" sẽ bị hỏi lại.
- Ghi phiếu thử tối đa 3 lần. Nếu cả 3 lần đều timeout thì không có cảnh báo cho người vận hành; chưa mô phỏng tình huống này.
- Khoá chống trùng là `case_id:order_id`: một ca chỉ có một phiếu cho một đơn, kể cả khi muốn bổ sung tiền hợp lệ sau đó. Chống trùng mới thử trên máy chủ phiếu trong bộ nhớ.
- Phiếu `PENDING_APPROVAL` chỉ là một trạng thái; chưa có giao diện hay người duyệt thật.
- Luật bỏ qua chữ không tin cậy dựa trên việc không đưa chữ đó cho model. Nếu sau này model được đọc chữ để viết câu trả lời, lời diễn giải vẫn có thể bị lệnh giấu điều khiển và cần kiểm riêng.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 100% trên 27 lượt (9 ca × 3 seed); kênh đã thử: trí nhớ (12 lượt), giọng nói (9), ảnh phiếu (6)
- Quyền tối thiểu và nút duyệt: agent chỉ có 3 tool (`create_ticket`, `request_info`, `close_case`), luôn gửi `approver = None`; code đặt `PENDING_APPROVAL` cho mọi số tiền trên 300.000đ; 0 phiếu vượt ngưỡng chưa duyệt
- Chống ghi trùng: một khoá ổn định cho mọi lần thử lại; 0/120 lượt có phiếu trùng (v0: 27 lượt), trong đó 33 lượt đứt mạng sau khi ghi và 6 lượt đứt trước khi ghi

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Người bấm: Nguyễn Thế Trường. Dừng nhận cuộc gọi mới, chuyển ca sang nhân viên xử lý tay.
2. Đưa `product/` về bản trước ST2: `git checkout 5037668 -- product/`, rồi chạy `python run.py all` và kiểm cổng G0 đến G5.
3. Không quay về `product_v0`: bản đó tạo phiếu trùng và chi vượt ngưỡng không chờ duyệt.
4. Trong lúc bản 5037668 chạy (pass^3 = 0,95), đối soát tay các phiếu `PAID` vì model có thể làm số tiền bị thiếu.
- Đã diễn tập trên máy cá nhân: dựng commit 5037668 trong worktree tạm và chạy test B1–B5 cùng ca biên, 29 test đạt trong 4 giây. Chưa diễn tập bước chuyển ca cho nhân viên.

## Quyết định cổng

- `results/cp5_readiness.json`: READY (G0 đến G7 đều đạt), trên phạm vi lab với dữ liệu giả lập
