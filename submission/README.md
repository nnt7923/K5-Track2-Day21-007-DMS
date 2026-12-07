# Day 21 · DMS — Bài nộp nhóm g03

Nhóm 5 người: Trường (lead), Long, Phú, Hiếu, Phúc. Gói đề `day21-g03-package.zip`, `driver_id = drv-g03`.

## Phiên bản

| Thành phần | Phiên bản |
|---|---|
| CVAT | CVAT Community 2.75.0 <!-- TODO: kiểm lại ở CVAT → About trên máy từng người --> |
| Toolkit | dms_lab 1.1.0 |
| Guideline | dms-lab-v1.1 (schema lab v1.1, 50 điểm / 7 cụm theo Bài 3) |
| Python | 3.11 <!-- TODO: python --version --> |

## Lệnh chạy lại

Chạy từ gốc repo, sau khi giải nén gói đề g03 và cài `requirements.txt`.

```bash
# Chuẩn bị (mỗi thành viên, trên máy mình)
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --config config/lab.yaml --cvat on
python -m dms_lab create-tasks --clips c1 --apply                 # Long   (B: c2 = Phú, C: c3 = Hiếu)
python -m dms_lab create-tasks --clips c1 --replica 2 --apply     # Phúc (gán độc lập)

# Lượt 1
python -m dms_lab export --out exports/before                     # từng annotator
python -m dms_lab normalize --input exports/before --out work/before
python -m dms_lab check --input work/before --out reports/before

# Sau review và sửa
python -m dms_lab export --out exports/after
python -m dms_lab normalize --input exports/after --out work/after
python -m dms_lab check --input work/after --out reports/after

# Đồng thuận trên c1 (phần chung)
python -m dms_lab export --replica 2 --out exports/overlap        # Phúc
python -m dms_lab normalize --input exports/overlap --out work/overlap
python -m dms_lab compare --ref work/after --pred work/overlap --intersect --out qc/agreement.json

# Quyết định QC và phiếu QC
python -m dms_lab qc --input qc/qc_input_after.yaml --before qc/qc_input_before.yaml --out qc/qc_summary.json
python -m dms_lab qc --form-template qc/qc_form.csv
```

ZIP export đã được làm sạch trước khi `normalize`: xoá tên tài khoản và email trong `<owner>`/`<assignee>`, giữ nguyên tên task, frame và nhãn (`lead/lead_tool.py nhan`).

## Nội dung thư mục

| Đường dẫn | Nội dung |
|---|---|
| `manifest/` | `clips.csv`, `frame_map.csv` của gói g03 |
| `exports/before/`, `exports/after/` | 6 ZIP annotations-only mỗi lượt (3 state + 3 landmark) |
| `exports/overlap/` | 2 ZIP gán độc lập c1 (`-r2`) |
| `normalized/` | đầu ra `normalize` từ `exports/after/` |
| `qc/before/`, `qc/after/` | `issues.csv`, `summary.json`, `report.html` |
| `qc/review_log.csv` | quyết định review từng flag, có bằng chứng |
| `qc/agreement.json` | `compare --intersect` giữa Long (c1) và Phúc (c1-r2) |
| `qc/qc_input_before.yaml`, `qc/qc_input_after.yaml`, `qc/qc_summary.json` | số lỗi đã xác nhận theo tầng và quyết định trước/sau |
| `qc/qc_form.csv` | phiếu QC A1–A8, B1–B7 |
| `report.md` | báo cáo ca khó, số liệu, phân xử, hạn chế |

## Đóng góp

| Thành viên | Vai trò | Đóng góp |
|---|---|---|
| Trường | Lead · Data engineer / QC | Phân công; gom và làm sạch ZIP; chạy normalize/check/compare; lập qc_input và phiếu QC; gom bài nộp. <!-- TODO --> |
| Long | Annotator A | Gán state c1 và 4 ảnh landmark c1 (gồm ảnh LaPa quay nghiêng); sửa flag c1; phân xử bất đồng c1 cùng Phúc. <!-- TODO --> |
| Phú | Annotator B · Reviewer | Gán state c2 và 4 ảnh landmark c2 (LaPa bị che); review N flag trong review_log.csv. <!-- TODO: điền N --> |
| Hiếu | Annotator C · Report | Gán state c3 và 4 ảnh landmark c3 (LaPa há miệng); viết report.md. <!-- TODO --> |
| Phúc | Annotator độc lập · Adjudicator | Gán độc lập c1 và 3 ảnh tổng hợp; phân xử bất đồng c1 cùng Long. <!-- TODO --> |

Dữ liệu: video và 9 ảnh là tổng hợp (`CC0-synthetic`, `perm-synth-0001`); 3 ảnh thật từ LaPa (phi thương mại, giảng dạy,
`lapa-licence-teaching`). Bài nộp không kèm ảnh hay video.
