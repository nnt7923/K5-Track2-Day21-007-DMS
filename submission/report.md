# Báo cáo Day 21 · DMS — nhóm g03

<!-- Hiếu điền. Dài 1–2 trang. Xoá mọi chữ TODO trước khi nộp. Số liệu lấy từ qc/qc_summary.json, qc/agreement.json, qc/review_log.csv. -->

## 1. Dữ liệu và phân công

3 clip tổng hợp 16 s / 30 fps (480 frame mỗi clip): `g03-c1` (fatigue, synthetic_rgb), `g03-c2` (distraction,
simulated_gray — không phải NIR), `g03-c3` (occlusion, synthetic_rgb); 9 ảnh landmark tổng hợp và 3 ảnh thật LaPa
(c1r quay nghiêng, c2r bị che, c3r há miệng). Long gán c1, Phú c2, Hiếu c3, Phúc gán độc lập c1; Trường gom và QC.

## 2. Ca khó và cách xử lý

| Clip / ảnh | Frame / điểm | Vì sao khó | Quyết định theo guideline |
|---|---|---|---|
| TODO | | | |
| TODO | | | |
| TODO | | | |

## 3. Kết quả kiểm tra trước / sau

| | Lượt 1 (before) | Sau sửa (after) |
|---|---:|---:|
| Số flag (`check`) — error / review / blocker | TODO | TODO |
| A_state_frames: lỗi xác nhận / mẫu số | TODO | TODO |
| A_landmark_points: lỗi xác nhận / mẫu số | TODO | TODO |
| B_events: lỗi xác nhận / mẫu số | TODO | TODO |
| Quyết định QC | TODO | TODO |

Mẫu số tính riêng từng tầng (frame state, điểm landmark, event), không cộng chung.

Review: TODO số flag đã xem; confirmed TODO, fixed TODO, false_positive TODO, unresolved TODO. Nêu 1–2 ví dụ false positive và vì sao nhãn vẫn đúng.

## 4. Đồng thuận và phân xử (c1)

`compare --intersect` giữa Long (ref) và Phúc (pred): TODO (frame_error_rate state, lệch event, NME / số điểm lệch landmark).

| Chỗ lệch | Long | Phúc | Quyết định | Lý do |
|---|---|---|---|---|
| TODO | | | | |

## 5. Quyết định cuối: TODO (Release / Hold / Rework)

Lý do: TODO — dựa trên tỉ lệ lỗi từng tầng so với ngưỡng 5 % / 10 %, quyền dữ liệu, reference đã phân xử, review đã xong.

## 6. Hạn chế

* Media tổng hợp và ảnh xám mô phỏng không đại diện cho camera NIR hay mặt người thật trong xe.
* Checker chỉ báo flag, không đo accuracy; tỉ lệ lỗi tính trên phần đã review, không phải toàn bộ.
* Đồng thuận chỉ đo trên c1 và 3 ảnh tổng hợp (một cặp người gán).
* TODO: hạn chế nhóm gặp thật (thời gian, ca guideline chưa rõ, …).
