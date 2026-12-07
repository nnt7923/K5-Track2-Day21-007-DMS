# Giao việc Day 21 · nhóm g03

Thông tin chung của gói đề (gửi kèm mọi tin nhắn):

* Gói đề: `day21-g03-package.zip` (Trường gửi qua kênh riêng của nhóm, **không** đưa lên GitHub).
* `driver_id` cho cả 3 clip: **`drv-g03`**. `face_uid` của box mặt: **`<clip_id>-drv`**, ví dụ `g03-c1-drv`, ảnh thật `g03-c1r-drv`.
* Mỗi clip dài 16 s, 30 fps, 480 frame (0–479). Mỗi task landmark có 3 ảnh tổng hợp và 1 ảnh LaPa.
* Ảnh thật LaPa chỉ gán **một** mặt, mặt có tâm gần điểm sau:

| Ảnh | Task | Tâm mặt (x, y) | Rộng mặt ≈ |
|---|---|---|---|
| `g03-c1r_lapa_8604096936_0.jpg` (quay nghiêng) | `day21-g03-landmark-g03-c1` | (740, 800) | 460 px |
| `g03-c2r_lapa_11895262983_1.jpg` (bị che) | `day21-g03-landmark-g03-c2` | (370, 442) | 286 px |
| `g03-c3r_lapa_6590115311_3.jpg` (há miệng/biểu cảm) | `day21-g03-landmark-g03-c3` | (296, 393) | 247 px |

---

## Tin nhắn chung (gửi cả nhóm)

> Nhóm mình là **g03**. Hạn nộp 23:59 hôm nay. Mỗi người làm trên CVAT của máy mình. Lead gom bài, chạy QC và nộp.
>
> **Việc ai cũng phải làm trước khi gán (≈20 phút):**
> 1. Clone fork của nhóm, cấu hình git bằng email noreply của GitHub.
> 2. Chạy CVAT v2.75.0 ở `http://localhost:8080`, tạo Personal Access Token có quyền ghi.
> 3. Ở gốc repo (PowerShell):
> ```powershell
> py -3.11 -m venv .venv
> $env:Path = "$((Resolve-Path '.venv\Scripts').Path);$env:Path"
> python -m pip install -r requirements.txt
> Copy-Item .env.example .env      # mở .env, dán token vào CVAT_TOKEN
> Expand-Archive day21-g03-package.zip -DestinationPath .
> python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
> python -m dms_lab preflight --config config/lab.yaml --cvat on
> ```
> Phải thấy `0 FAIL` và `[PASS] CVAT auth`. Báo lên nhóm khi xong; kẹt quá 10 phút thì báo Trường.
> 4. Làm thử E1–E4 (STUDENT_LAB.md mục 5.1) khoảng 15 phút trước khi gán thật.
>
> **Khi gửi ZIP cho Trường:** chỉ gửi ZIP annotations-only (lệnh `dms_lab export` hoặc UI với "Save images" **tắt**). Tên file không quan trọng, Trường có script tự đọc tên task và xoá email/tên tài khoản. Không gửi ảnh, video, `.env`, token.
>
> **Không** commit/push gì lên fork. Trường là người duy nhất commit thư mục `submission/`.

---

## Long · Annotator A · clip c1

> Long gán **clip c1** và task landmark c1.
> ```powershell
> python -m dms_lab create-tasks --clips c1            # dry-run: phải thấy 2 task
> python -m dms_lab create-tasks --clips c1 --apply    # day21-g03-state-g03-c1 + day21-g03-landmark-g03-c1 (4 ảnh)
> ```
> 1. **State c1**: một track `face_state` từ frame 0 tới 479, `role=driver`, `driver_id=drv-g03`. Clip c1 có tag *fatigue*: chú ý chớp mắt và nhắm mắt, ngáp. `eyes_closed` cần ≥ 16 frame, `yawn` ≥ 30 frame. Đặt `true` ở frame bắt đầu, `false` ở frame end+1. Ghi lại frame của ca khó gửi Hiếu.
> 2. **Landmark c1**: 3 ảnh tổng hợp + ảnh LaPa quay nghiêng (tâm (740, 800)). Điểm bên má khuất vẫn phải có: `occluded` hoặc `outside` + `visibility_reason`.
> 3. **~1:15** – export và gửi Trường:
> ```powershell
> python -m dms_lab export --out exports/before
> python -m dms_lab normalize --input exports/before --out work/before
> python -m dms_lab check --input work/before --out reports/before
> ```
> Gửi 2 ZIP trong `exports/before/`. **Không** cho Phúc xem nhãn của mình.
> 4. Nhận flag c1 từ Phú → mở link trong `reports/before/report.html` **trên máy mình** → sửa → Save → `python -m dms_lab export --out exports/after` → gửi 2 ZIP mới.
> 5. **~2:20** – nhận `qc/agreement.json` từ Trường, ngồi với Phúc phân xử các chỗ lệch c1. Nếu bản của mình sai thì sửa và gửi lại ZIP after.

## Phú · Annotator B · clip c2 + Reviewer

> Phú gán **clip c2** và làm **Reviewer**.
> ```powershell
> python -m dms_lab create-tasks --clips c2
> python -m dms_lab create-tasks --clips c2 --apply
> ```
> 1. **State c2** (tag *distraction*, ảnh xám mô phỏng): chú ý `head`, `gaze`. `gaze=phone` chỉ khi thấy rõ đang nhìn điện thoại; cúi đầu nhìn đùi là `other`. Event `phone` ≥ 30 frame.
> 2. **Landmark c2**: ảnh LaPa bị che (tâm (370, 442)). Điểm sau kính râm/tay/micro → `outside` + lý do (sunglasses, hand…).
> 3. **~1:15** – export và gửi Trường 2 ZIP (`python -m dms_lab export --out exports/before`).
> 4. **~1:35** – nhận `report.html` + `review_log.csv` từ Trường. **Review trước, sửa sau.** Với mỗi flag điền:
>    * `status`: `confirmed` (lỗi thật, chưa sửa) / `fixed` (đã sửa trên CVAT) / `false_positive` (flag sai, nhãn đúng) / `unresolved` (chưa đủ căn cứ);
>    * `decision`: một câu ngắn, ví dụ "eye phải là unknown + asymmetric";
>    * `evidence_ref`: đã xem gì, ví dụ "c2 frame 210–214, mắt trái nhắm, mắt phải mở".
>
>    Cần **ít nhất 3 flag khác nhau** điền đủ cả 3 cột. Xem được càng nhiều càng tốt.
> 5. Chuyển flag theo cột `clip_id`: `g03-c1`/`g03-c1r` → Long, `g03-c3`/`g03-c3r` → Hiếu, c2 thì tự sửa. Khi người khác báo đã sửa, đổi `status` sang `fixed`.
> 6. Sửa c2 → export `exports/after` → gửi Trường 2 ZIP + `review_log.csv` cuối cùng (**trước 2:15**).

## Hiếu · Annotator C · clip c3 + Report

> Hiếu gán **clip c3** và viết **báo cáo**.
> ```powershell
> python -m dms_lab create-tasks --clips c3
> python -m dms_lab create-tasks --clips c3 --apply
> ```
> 1. **State c3** (tag *occlusion*): khẩu trang kín → `mouth=occluded`; kính râm → mắt `occluded`. Trường nào `unknown`/`occluded` thì phải có `review_reason` và bật `can_review`. Không quan sát được bằng chứng thì event = `unknown`, **không** phải `false`.
> 2. **Landmark c3**: ảnh LaPa há miệng (tâm (296, 393)). Tách rõ môi ngoài (30–41) và môi trong (42–49).
> 3. **~1:15** export và gửi Trường 2 ZIP. Sửa flag c3 khi Phú chuyển, export `exports/after`, gửi lại.
> 4. **Trong lúc gán**: ghi lại 3–5 ca khó (clip, frame, vì sao khó, quyết định).
> 5. **2:35–2:50**: điền `submission/report.md` (Trường đã để sẵn khung) bằng số liệu Trường gửi (`qc_summary.json`, `agreement.json`) và ghi chú phân xử của Long + Phúc. Kiểm bảng đóng góp trong `submission/README.md`. Xoá hết chữ `TODO`.

## Phúc · Annotator độc lập c1-r2 + Adjudicator

> Phúc gán **lại clip c1 độc lập** để đo đồng thuận.
> ```powershell
> python -m dms_lab create-tasks --clips c1 --replica 2
> python -m dms_lab create-tasks --clips c1 --replica 2 --apply   # day21-g03-state-g03-c1-r2 + day21-g03-landmark-g03-c1-r2 (3 ảnh)
> ```
> 1. Gán c1 + 3 ảnh tổng hợp **chỉ theo guideline**. **Không xem** nhãn, ảnh chụp màn hình hay ghi chú của Long trước khi xong.
> 2. Xong thì export và gửi Trường 2 ZIP `-r2`:
> ```powershell
> python -m dms_lab export --replica 2 --out exports/overlap
> ```
> 3. **~2:20** – nhận `qc/agreement.json`, cùng Long phân xử từng chỗ lệch (state theo frame, event start/end, điểm landmark). Ghi bảng ngắn gồm chỗ lệch, quyết định và lý do, rồi gửi Hiếu + Trường.

---

## Trường · Lead / Data engineer / QC (việc của bạn)

Bộ công cụ: `lead/lead_tool.py` (chạy từ gốc repo, trong venv). ZIP thành viên gửi bỏ vào `inbox/before`, `inbox/after`, `inbox/overlap`. Script tự đọc tên task, từ chối ZIP có ảnh hoặc trùng task, xoá email và username rồi ghi vào `exports/<vòng>/`.

| Lúc | Lệnh | Gửi đi |
|---|---|---|
| Bất cứ lúc nào | `python lead/lead_tool.py kiem` | – |
| 1:15 | `python lead/lead_tool.py nhan --vong before` → `python lead/lead_tool.py chay --vong before` | `reports/before/report.html` + `qc/review_log.csv` → Phú |
| 2:10 | `nhan --vong after` → `chay --vong after` (thành viên gửi lại bản mới: thêm `--ghi-de` ở `nhan`) | – |
| khi Phúc gửi | `nhan --vong overlap` → `chay --vong overlap` (sau khi đã có `work/after`) | `qc/agreement.json` → Long + Phúc |
| 2:25 | lấy `review_log.csv` cuối của Phú bỏ vào `qc/`, rồi `qc-nhap` → **đọc và sửa** `qc/qc_input_*.yaml` → `qc` | `qc/qc_summary.json` + số liệu → Hiếu |
| 2:30 | điền `qc/qc_form.csv` (result pass/fail/n/a, evidence, reviewer, reviewed_at) | – |
| 2:50 | `python lead/lead_tool.py gom` → sửa đến khi hết `[LOI]` → commit, push, tag, nộp LMS | link fork → LMS |

Lưu ý khi sửa `qc_input_*.yaml`: script chỉ đếm nháp. State đếm theo số frame của flag, landmark và event đếm mỗi flag một lỗi. Mỗi tầng giữ mẫu số riêng. `reference_ok: true` chỉ khi Long + Phúc đã phân xử xong.

Trước khi tag:
* đổi tên fork thành `K5-<Lớp>-Track2-DAY21-<TenNhom>-DMS` và cập nhật `git remote set-url origin ...`;
* `git diff --cached --name-only` chỉ có file trong `submission/`, không có ảnh, video hay `.env`.
