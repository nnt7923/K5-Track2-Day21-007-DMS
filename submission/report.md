# Báo cáo Day 21 · DMS — nhóm g03

## 1. Dữ liệu và phân công

3 clip tổng hợp 16 s / 30 fps (480 frame mỗi clip): `g03-c1` (fatigue, synthetic_rgb), `g03-c2` (distraction,
simulated_gray — không phải NIR), `g03-c3` (occlusion, synthetic_rgb); 9 ảnh landmark tổng hợp và 3 ảnh thật LaPa
(c1r quay nghiêng, c2r bị che, c3r há miệng). Long gán c1, Phú c2, Hiếu c3, Phúc gán độc lập c1; Trường gom và QC.

Mỗi người gán trên CVAT chạy ở máy mình. Chỉ ZIP annotations-only (đã xoá tên và email trong `<owner>`/`<assignee>`)
được chuyển giữa các máy. Guideline dms-lab-v1.1, toolkit dms_lab 1.1.0; CVAT trên máy Hiếu là 2.74.1 (preflight cảnh
báo bản đã thử nghiệm là 2.75). Overlap đo đồng thuận gồm clip c1 và 3 ảnh tổng hợp của c1: bản của Long là tham chiếu,
bản của Phúc (`-r2`) là bản so sánh.

## 2. Ca khó và cách xử lý

| Clip / ảnh | Frame / điểm | Vì sao khó | Quyết định theo guideline |
|---|---|---|---|
| g03-c3 | 228–254 | Kính râm che cả hai mắt, không thấy mí hay hướng nhìn | `eye_left`/`eye_right`/`eye` = `occluded`, `gaze=unknown`, `eyes_closed_event=unknown`, `review_reason=occlusion`, `can_review` bật. Không quan sát được thì event là unknown, không phải false (§4.2) |
| g03-c3 | 296–329 và 360–394 | Khẩu trang kín che miệng; có thể có ngáp bên dưới mà không thấy | `mouth=occluded`, `yawn_event=unknown`, `review_reason=occlusion`. Không nối event qua đoạn unknown (§4.1, §4.2) |
| g03-c3 | 174–192 | Tay che mắt trái (theo ảnh), mắt phải vẫn mở | `eye_left=occluded`, `eye_right=open`, nên `eye=occluded` theo luật tổng hợp; `eyes_closed_event=unknown`, `occlusion` (§4.1) |
| g03-c3 | 125–139 (n = 15); 124 và 140–141 | Bẫy 15 frame: nhắm đúng 0,5 s; frame 124 và 140–141 mắt còn khe hở khoảng 30 % | 125–139 `eye=closed`, 124 và 140–141 `half`; `eyes_closed_event=false`, vì cần ≥ 16 frame (> 0,5 s). Frame 124 là ranh giới quyết định: coi là closed thì thành 16 frame và event phải true |
| g03-c1-r2 | 71–85 (n = 15) | Bẫy 15 frame trên c1 (bản gán độc lập) | `eye=closed` cả 15 frame nhưng `eyes_closed_event=false` (§4.2: 15 frame = 0,5 s là chưa đủ) |
| g03-c3 | 55–84 (n = 30) | Ngáp vừa đúng ngưỡng; phải xem cả đoạn để phân biệt với nói / mở miệng | `mouth=yawn`; `yawn_event` true ở frame 55, false ở 85 (end + 1). 30 frame = 1 s nên đủ ngưỡng |
| g03-c1 và g03-c1-r2 | 126–154 (n = 29) | Ngáp ngắn hơn ngưỡng 1 frame; Long và Phúc gán độc lập đều ra đúng 29 frame | State vẫn `mouth=yawn`, nhưng `yawn_event=false` vì 29 < 30 frame (§4.2) |
| g03-c3 | 472–479 (n = 8) | Nhắm mắt chạm frame cuối clip | `eye=closed`, `eyes_closed_event=true` + `review_reason=partial_event`; công cụ ghi `pending`, không tính là positive. Flag `EVENT_DURATION` là false positive |
| g03-c3 | 21–29 | Ảnh mờ, vẫn thấy mống mắt mở và môi khép | Giữ giá trị nhìn thấy được, thêm `review_reason=blur` và `can_review` (guideline chưa nói rõ ca này, xem mục 6) |
| g03-c3_f00178 | `mattrai` 14–21, p30 | Bàn tay che cả mắt trái; cánh tay che khoé môi trái | `occluded` + `visibility_reason=hand`, vị trí ước lượng theo mắt đối xứng (§4.3: tay che mắt, hình dạng còn suy ra được). Flag `VISIBILITY_MIN` (0 điểm visible) là false positive |
| g03-c3_f00233 | 14–29, p10 | Kính râm che hai mắt; gọng che đầu sống mũi | 16 điểm mắt `outside` + `sunglasses` (mất căn cứ, §4.3); p10 `occluded` |
| g03-c3_f00319 | 30–49, p12–13 | Khẩu trang che hai môi và nửa dưới mũi | 20 điểm môi `outside` + `mask`; p12–13 `occluded` + `mask` |
| g03-c2r (LaPa) | mắt (14–29) | Mắt sau kính râm trên ảnh thật. Guideline §4.3 coi mắt sau kính râm là `outside`, nhưng §4.4 chấm ảnh thật theo vị trí và tính điểm `outside` là sai | Giữ `occluded` + `sunglasses`, ước lượng vị trí theo viền kính và đường lông mày (bản sửa dời cụm mắt khoảng 10–12 px). Lý do: ảnh LaPa chỉ chấm vị trí, điểm `outside` bị tính sai. Flag `VISIBILITY_MIN` là false positive |
| g03-c3r (LaPa) | môi 30–49 | Miệng há to, viền môi trong và ngoài cách xa nhau | Môi ngoài đặt theo viền ngoài, môi trong theo mép răng / khoang miệng; đặt vị trí cho mọi điểm |

## 3. Kết quả kiểm tra trước / sau

| | Lượt 1 (before) | Sau sửa (after) |
|---|---:|---:|
| Số flag (`check`) — error / review / blocker | 0 / 6 / 0 | 0 / 6 / 0 |
| A_state_frames: lỗi xác nhận / mẫu số | 0 / 1440 (0 %) | 0 / 1440 (0 %) |
| A_landmark_points: lỗi xác nhận / mẫu số | 2 / 600 (0,33 %) | 0 / 600 (0 %) |
| B_events: lỗi xác nhận / mẫu số | 0 / 5 (0 %) | 0 / 5 (0 %) |
| Quyết định QC | Hold (chưa có reference phân xử, review chưa xong) | Release |

Mẫu số tính riêng từng tầng (frame state, điểm landmark, event), không cộng chung.

Review (`qc/review_log.csv`, Phú review 6 flag, Trường thêm 1 lỗi tìm khi soát tay): 7 dòng — false_positive 6, fixed 1, confirmed 0, unresolved 0. Ví dụ false positive: `EVENT_DURATION` ở c1 466–479 và c3 472–479 — mắt nhắm chạm frame cuối nên ngắn hơn 16 frame; nhãn đúng §4.2 (true + `partial_event`), công cụ chỉ để `pending`. `VISIBILITY_MIN` ở c3_f00178 — tay che kín mắt trái nhưng hình dạng còn suy ra được, `occluded` + `hand` đúng §4.3. Lỗi thật duy nhất không do `check` bắt: trên ảnh LaPa c1r, p30 và p42 để `occluded` với `visibility_reason=none` (luật `OUTSIDE_REASON` chỉ xét điểm outside); Long đã đặt `pose`, vị trí không đổi. Ngoài ra Phú dời 24 điểm trên ảnh LaPa c2r (cụm mắt ≈10–12 px) — cải thiện vị trí, không đổi flag. Giữa hai lượt c3 không thay đổi; c1 và c2 chỉ đổi phần landmark ảnh LaPa.

## 4. Đồng thuận và phân xử (c1)

`compare --intersect` giữa Long (ref, bản after) và Phúc (pred), trước phân xử: event `eyes_closed` khớp hoàn toàn (TP = 1, F1 = 1,0, lệch biên 0 frame; đoạn chạm biên 466–479 cả hai để `pending`); `head`, `eye_right`, `yawn_event`, `eyes_closed_event` khớp 100 %; `eye_left` 98,8 % (κ = 0,96); `mouth` 75,8 % (κ = 0,29). 167/480 frame (34,8 %) có ít nhất một trường khác nhau, phần lớn do một đoạn miệng 116 frame và cách xử lý `gaze` khi nhắm mắt. Landmark: 141/150 điểm trong dung sai ±5 px, NME = 0,0096, 9 điểm lệch 5–6,5 px (đầu/cuối lông mày, góc ngoài mắt phải p26 trên f00028 và f00191).

| Chỗ lệch | Long | Phúc | Quyết định | Lý do |
|---|---|---|---|---|
| `mouth` 196–311 (116 frame) | closed | talk | Giữ `closed` (Long) | Không thấy môi mấp máy rõ theo nhịp nói; guideline chỉ dùng `talk` khi có bằng chứng đang nói |
| `eye_left`/`eye` 188–193 | open/half → eye open/half | closed → eye unknown + asymmetric | Giữ open/half (Long) | Mí trái chưa che ≥ 80 % nên chưa phải `closed`; half + open gộp thành `half` (§4.1), không cần `asymmetric` |
| `gaze` khi nhắm mắt (18–33, 71–85, 238–240, 466–479) | unknown + `other` | road | Giữ `unknown` + `other` (Long) | Mắt nhắm thì không quan sát được hướng nhìn; không suy `road` từ hướng đầu |
| Landmark p26, p5–6, p8–9, p1, p12 (f00028, f00191) | — | lệch 5–6,5 px | Giữ vị trí của Long | Góc mắt và đầu/cuối lông mày đặt đúng điểm tận cùng của viền (§4.3); lệch nằm sát dung sai ±5 px |

## 5. Quyết định cuối: Release

Lý do: sau sửa mọi tầng 0 % lỗi đã xác nhận (≤ 5 %): state 0/1440 frame, landmark 0/600 điểm, event 0/5; quyền dữ liệu đủ (perm-synth-0001, lapa-licence-teaching); reference c1 đã phân xử (Long + Phúc); 6/6 flag đã review, không còn lỗi nghiêm trọng chưa phân xử. Lượt 1 là Hold vì lúc đó chưa có reference phân xử và review chưa xong (tỉ lệ lỗi landmark 0,33 %). Quyết định chỉ áp cho mẫu đã kiểm, không phải tuyên bố về sản phẩm.

Đồng thuận sau phân xử: cả 4 chỗ lệch giữ theo bản của Long, nên bản after của Long là reference và không phải sửa thêm; khác biệt nằm ở bản gán độc lập. 34,8 % frame có ít nhất một trường lệch cho thấy guideline còn chỗ mơ hồ (talk/closed, gaze khi nhắm mắt) — xem mục 6.

## 6. Hạn chế

* Media tổng hợp và ảnh xám mô phỏng không đại diện cho camera NIR hay mặt người thật trong xe.
* Checker chỉ báo flag, không đo accuracy; tỉ lệ lỗi tính trên phần đã review, không phải toàn bộ.
* Đồng thuận chỉ đo trên c1 và 3 ảnh tổng hợp (một cặp người gán).
* Mẫu nhỏ: 3 clip × 16 s. Tầng B_events chỉ có vài event, nên một lỗi đã làm tỉ lệ nhảy hàng chục phần trăm; ngưỡng 5 % / 10 % ở tầng này rất nhạy.
* c2 và c3 chỉ có một người gán: sai lệch hệ thống của từng người (ví dụ ranh giới half/closed) không được phát hiện bằng đồng thuận.
* Ranh giới chủ quan quyết định event: một frame half/closed ở mức khoảng 80 % mí che (frame 124 của c3) đổi 15 thành 16 frame; ngáp 29 so với 30 frame (c1-r2).
* Guideline chưa rõ: ảnh mờ nhưng vẫn quan sát được nên giữ giá trị hay để unknown + `blur` (nhóm chọn giữ giá trị + `blur`); mắt sau kính râm trên ảnh LaPa mâu thuẫn giữa §4.3 (outside) và cách chấm §4.4 (outside tính là sai vị trí).
* Occlusion làm giảm mẫu số: frame unknown/occluded bị loại khỏi phép so state, nên tỉ lệ lỗi c3 chỉ phản ánh phần quan sát được (27/480 frame c3 có ít nhất một trường unknown).
* CVAT giữa các máy có thể khác phiên bản (máy Hiếu 2.74.1, bản đã thử nghiệm 2.75). Link "open job/frame" trong report gộp chỉ đúng cho task trên máy chạy `check`.
* Công cụ hỗ trợ: phần gán c3 (video + 3 ảnh tổng hợp) có dùng coding agent (tách đặc trưng theo màu, xem từng frame quanh ranh giới, ghi lên CVAT qua API); nhãn được kiểm bằng `check` (TODO Hiếu: thêm "và rà lại trên CVAT" khi đã tự rà). Ảnh thật LaPa gán tay, không gửi ra dịch vụ ngoài theo giấy phép.
