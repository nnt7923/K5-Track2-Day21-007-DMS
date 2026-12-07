"""Bo cong cu cua lead (Data engineer / QC) - Day 21 DMS, nhom g03.

Chay tu GOC REPO, trong venv da cai requirements:

    python lead/lead_tool.py kiem                      # xem dang o buoc nao, con thieu gi
    python lead/lead_tool.py nhan --vong before        # inbox/before/*.zip -> lam sach -> exports/before/
    python lead/lead_tool.py chay --vong before        # normalize + check -> work/before, reports/before (+ qc/review_log.csv)
    python lead/lead_tool.py nhan --vong after   ;  python lead/lead_tool.py chay --vong after
    python lead/lead_tool.py nhan --vong overlap ;  python lead/lead_tool.py chay --vong overlap   # compare --intersect
    python lead/lead_tool.py qc-nhap                   # nhap qc/qc_input_before.yaml + after.yaml + qc/qc_form.csv
    python lead/lead_tool.py qc                        # Release / Hold / Rework -> qc/qc_summary.json
    python lead/lead_tool.py gom                       # gom submission/ + kiem tra truoc khi commit

Nguyen tac: khong bao gio sua file ZIP goc trong inbox/, khong ghi de export da co (tru khi --ghi-de),
khong goi CVAT, khong dua anh/video vao submission/.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
VONG = ("before", "after", "overlap")
MEDIA_EXT = {".png", ".jpg", ".jpeg", ".mp4", ".avi", ".mov", ".mkv", ".webp", ".bmp", ".gif", ".tif", ".tiff"}
REVIEW_STATUS = {"confirmed", "fixed", "false_positive", "unresolved"}

LANDMARK_RULES = {"DUPLICATE_POINT_ID", "MISSING_POINT_ID", "INVALID_COORD", "BAD_GROUP", "OUT_OF_FRAME_VISIBLE",
                  "OUTSIDE_REASON", "VISIBILITY_MIN"}
EVENT_RULES = {"EVENT_RANGE", "EVENT_DURATION", "EVENT_OVERLAP", "EVENT_UNKNOWN", "EVENT_STATE_CONFLICT"}

OK, LOI, CANH = "[OK]  ", "[LOI] ", "[CHU Y]"


# ----------------------------------------------------------------------------- tien ich
def p(*a):
    print(*a, flush=True)


def doc_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def manifest_dir(args) -> Path:
    return (ROOT / args.manifest).resolve()


def clip_ids(args) -> tuple[list[str], list[str]]:
    """(clip video, clip anh that) tu clips.csv."""
    rows = doc_csv(manifest_dir(args) / "clips.csv")
    if not rows:
        sys.exit(f"{LOI}Khong thay {manifest_dir(args) / 'clips.csv'} - giai nen goi de vao goc repo truoc.")
    videos = [r["clip_id"] for r in rows if not r["clip_id"].endswith("r")]
    stills = [r["clip_id"] for r in rows if r["clip_id"].endswith("r")]
    return videos, stills


def ten_task_mong_doi(args, vong: str) -> list[str]:
    videos, _ = clip_ids(args)
    grp = videos[0].split("-")[0]  # g03
    prefix = f"day21-{grp}"
    if vong == "overlap":
        c1 = videos[0]
        return [f"{prefix}-state-{c1}-r2", f"{prefix}-landmark-{c1}-r2"]
    out = []
    for c in videos:
        out += [f"{prefix}-state-{c}", f"{prefix}-landmark-{c}"]
    return out


def chay_dms(*cmd: str) -> int:
    full = [sys.executable, "-m", "dms_lab", *cmd]
    p("  $ python -m dms_lab " + " ".join(cmd))
    r = subprocess.run(full, cwd=ROOT)
    return r.returncode


# ----------------------------------------------------------------------------- nhan ZIP
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PERSON_BLOCK_RE = re.compile(r"(<(owner|assignee)>)(.*?)(</\2>)", re.S)


def lam_sach_xml(text: str) -> tuple[str, int]:
    """Xoa ten dang nhap/email trong <owner>, <assignee> va moi email con sot. Giu nguyen moi thu khac."""
    n = 0

    def _block(m):
        nonlocal n
        inner = m.group(3)
        new = re.sub(r"<username>.*?</username>", "<username>redacted</username>", inner, flags=re.S)
        new = re.sub(r"<email>.*?</email>", "<email></email>", new, flags=re.S)
        if new != inner:
            n += 1
        return m.group(1) + new + m.group(4)

    text = PERSON_BLOCK_RE.sub(_block, text)
    text, k = EMAIL_RE.subn("redacted@example.invalid", text)
    return text, n + k


def ten_task_trong_xml(text: str) -> str | None:
    meta = re.search(r"<meta>(.*?)</meta>", text, re.S)
    if not meta:
        return None
    m = re.search(r"<(task|job)>.*?<name>(.*?)</name>", meta.group(1), re.S)
    return m.group(2).strip() if m else None


def cmd_nhan(args):
    vong = args.vong
    inbox = ROOT / (args.inbox or f"inbox/{vong}")
    out = ROOT / "exports" / vong
    mong_doi = ten_task_mong_doi(args, vong)
    if not inbox.exists():
        inbox.mkdir(parents=True)
        p(f"{CANH} Da tao {inbox.relative_to(ROOT)}. Bo cac ZIP thanh vien gui vao do roi chay lai.")
        return 1
    zips = sorted(inbox.glob("*.zip"))
    if not zips:
        p(f"{CANH} {inbox.relative_to(ROOT)} chua co ZIP nao.")
        return 1
    out.mkdir(parents=True, exist_ok=True)
    da_nhan: dict[str, Path] = {}
    loi = 0
    for z in zips:
        try:
            zf = zipfile.ZipFile(z)
        except zipfile.BadZipFile:
            p(f"{LOI}{z.name}: khong phai ZIP hop le."); loi += 1; continue
        names = [n for n in zf.namelist() if not n.endswith("/")]
        media = [n for n in names if Path(n).suffix.lower() in MEDIA_EXT]
        xmls = [n for n in names if n.lower().endswith(".xml")]
        if media:
            p(f"{LOI}{z.name}: co {len(media)} file anh/video -> export lai, TAT 'Save images'."); loi += 1; continue
        if len(xmls) != 1:
            p(f"{LOI}{z.name}: can dung 1 file XML, thay {len(xmls)}."); loi += 1; continue
        text = zf.read(xmls[0]).decode("utf-8")
        task = ten_task_trong_xml(text) or z.stem
        if task not in mong_doi:
            p(f"{LOI}{z.name}: task '{task}' khong thuoc vong {vong}. Mong doi: {', '.join(mong_doi)}"); loi += 1; continue
        if task in da_nhan:
            p(f"{LOI}{z.name}: trung task '{task}' voi {da_nhan[task].name} - bo bot mot file."); loi += 1; continue
        clean, n = lam_sach_xml(text)
        dst = out / f"{task}.zip"
        if dst.exists() and not args.ghi_de:
            p(f"{CANH} {dst.relative_to(ROOT)} da co -> giu nguyen (them --ghi-de neu thanh vien gui ban moi).")
            da_nhan[task] = z
            continue
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as w:
            for n_ in names:
                data = clean.encode("utf-8") if n_ == xmls[0] else zf.read(n_)
                w.writestr(n_, data)
        dst.write_bytes(buf.getvalue())
        da_nhan[task] = z
        p(f"{OK}{z.name} -> {dst.relative_to(ROOT)}  (da xoa {n} thong tin ca nhan)")
    thieu = [t for t in mong_doi if t not in da_nhan]
    p("")
    p(f"Vong {vong}: {len(da_nhan)}/{len(mong_doi)} task.")
    for t in thieu:
        p(f"  {LOI}con thieu: {t}.zip")
    return 1 if (loi or thieu) else 0


# ----------------------------------------------------------------------------- chay pipeline
def cmd_chay(args):
    vong = args.vong
    exp = ROOT / "exports" / vong
    mong_doi = ten_task_mong_doi(args, vong)
    co = {z.stem for z in exp.glob("*.zip")} if exp.exists() else set()
    thieu = [t for t in mong_doi if t not in co]
    if thieu:
        p(f"{CANH} exports/{vong} con thieu: {', '.join(thieu)} - van chay de tu kiem, nhung KHONG dung ket qua nay de nop.")
    work = f"work/{vong}"
    rc = chay_dms("normalize", "--input", f"exports/{vong}", "--out", work, "--manifest", args.manifest)
    if rc != 0:
        p(f"{LOI}normalize that bai (exit {rc}). Doc loi o tren; thuong la ZIP sai task hoac thieu goi de.")
        return rc
    if vong == "overlap":
        if not (ROOT / "work/after/states.csv").exists():
            p(f"{LOI}Chua co work/after - chay vong after truoc (ref cua compare la ban after cua Long).")
            return 1
        (ROOT / "qc").mkdir(exist_ok=True)
        rc = chay_dms("compare", "--ref", "work/after", "--pred", "work/overlap", "--intersect", "--out", "qc/agreement.json")
        if rc == 0:
            p(f"{OK}qc/agreement.json - gui cho Long + Phuc de phan xu bat dong c1.")
        return rc
    rc = chay_dms("check", "--input", work, "--out", f"reports/{vong}")
    if rc == 1:
        p(f"{LOI}check loi khi chay."); return 1
    tom_tat_issues(ROOT / f"reports/{vong}/issues.csv")
    p(f"  report: reports/{vong}/report.html  (exit {rc}: {'co blocker' if rc == 2 else 'khong co blocker'})")
    if vong == "before":
        log = ROOT / "qc/review_log.csv"
        if not log.exists():
            log.parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / "reports/before/issues.csv", log)
            p(f"{OK}Da tao qc/review_log.csv tu issues.csv -> gui Phu cung reports/before/report.html.")
        else:
            p(f"{CANH} qc/review_log.csv da co -> giu nguyen (khong ghi de review cua Phu).")
    return 0


def tom_tat_issues(path: Path):
    rows = doc_csv(path)
    if not rows:
        p(f"{OK}Khong co flag nao."); return
    by: dict[tuple, int] = {}
    for r in rows:
        k = (r.get("clip_id", ""), r.get("severity", ""), r.get("rule_id", ""))
        by[k] = by.get(k, 0) + 1
    p(f"  {len(rows)} flag:")
    for (clip, sev, rule), n in sorted(by.items()):
        p(f"    {clip:<9} {sev:<7} {rule:<24} x{n}")


# ----------------------------------------------------------------------------- QC
def tang_cua(rule: str) -> str:
    if rule in EVENT_RULES:
        return "B_events"
    if rule in LANDMARK_RULES:
        return "A_landmark_points"
    return "A_state_frames"


def so_don_vi(r: dict, tang: str) -> int:
    """State: dem so frame bi anh huong; landmark/event: 1 dong = 1 loi."""
    if tang == "A_state_frames":
        try:
            return max(1, int(r["source_frame_end"]) - int(r["source_frame_start"]) + 1)
        except (KeyError, ValueError):
            return 1
    return 1


def mau_so(work: Path) -> dict:
    return {
        "A_state_frames": len(doc_csv(work / "states.csv")),
        "A_landmark_points": len(doc_csv(work / "landmarks.csv")),
        "B_events": len(doc_csv(work / "events.csv")),
    }


def viet_yaml(path: Path, tieu_de: str, n: dict, err: dict, crit: dict, ghi_chu: list[str]):
    lines = [f"# {tieu_de}", "# Tao boi lead/lead_tool.py qc-nhap. Day la SO NHAP: doi chieu voi qc/review_log.csv roi sua tay.",
             *[f"# {g}" for g in ghi_chu], "layers:"]
    for t in ("A_state_frames", "A_landmark_points", "B_events"):
        extra = f", critical_unresolved: {crit[t]}" if t == "B_events" or crit[t] else ""
        lines.append(f"  - {{name: {t}, sample_n: {n[t]}, confirmed_errors: {err[t]}{extra}}}")
    lines += ["permission_ok: true       # clips.csv co license_id + permission_ref cho moi clip",
              "reference_ok: true        # dat false neu Long + Phuc CHUA phan xu xong bat dong c1",
              "review_complete: true     # dat false neu con flag chua xem trong review_log", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def cmd_qc_nhap(args):
    qc = ROOT / "qc"; qc.mkdir(exist_ok=True)
    log = doc_csv(qc / "review_log.csv")
    if not log:
        p(f"{LOI}Chua co qc/review_log.csv (Phu dien sau vong before)."); return 1
    bad = [r for r in log if r.get("status") not in REVIEW_STATUS or not r.get("decision") or not r.get("evidence_ref")]
    hop_le = [r for r in log if r not in bad]
    p(f"review_log: {len(hop_le)} dong hop le, {len(bad)} dong chua du status/decision/evidence_ref.")
    if len(hop_le) < 3:
        p(f"{CANH} Can it nhat 3 dong hop le de duoc tinh diem.")
    zero = {t: 0 for t in ("A_state_frames", "A_landmark_points", "B_events")}

    # lan 1: loi da xac nhan = confirmed + fixed
    err_b, crit_b = dict(zero), dict(zero)
    for r in hop_le:
        t = tang_cua(r.get("rule_id", ""))
        if r["status"] in ("confirmed", "fixed"):
            err_b[t] += so_don_vi(r, t)
        if r["status"] == "unresolved" and r.get("severity") == "error":
            crit_b[t] += 1
    # sau sua: confirmed chua sua + flag error moi trong reports/after chua duoc danh dau false_positive
    err_a, crit_a = dict(zero), dict(crit_b)
    fp = {r["issue_id"] for r in hop_le if r["status"] == "false_positive"}
    for r in hop_le:
        if r["status"] == "confirmed":
            t = tang_cua(r.get("rule_id", "")); err_a[t] += so_don_vi(r, t)
    after_err = [r for r in doc_csv(ROOT / "reports/after/issues.csv") if r.get("severity") == "error" and r["issue_id"] not in fp]
    for r in after_err:
        t = tang_cua(r.get("rule_id", "")); err_a[t] += so_don_vi(r, t)

    files = [(qc / "qc_input_before.yaml", "QC lan 1 (truoc khi sua)", mau_so(ROOT / "work/before"), err_b, crit_b,
              ["confirmed_errors = dong review_log co status confirmed hoac fixed (state tinh theo so frame)."]),
             (qc / "qc_input_after.yaml", "QC sau khi sua", mau_so(ROOT / "work/after"), err_a, crit_a,
              ["confirmed_errors = dong confirmed chua sua + flag error trong reports/after khong phai false_positive.",
               f"reports/after con {len(after_err)} flag error tinh vao day - review xong thi sua lai so nay."])]
    for path, title, n, e, c, notes in files:
        if not n["A_state_frames"]:
            p(f"{CANH} Bo qua {path.name}: chua co work/{'before' if 'before' in path.name else 'after'}."); continue
        if path.exists() and not args.ghi_de:
            p(f"{CANH} {path.relative_to(ROOT)} da co -> giu nguyen (--ghi-de de tao lai)."); continue
        viet_yaml(path, title, n, e, c, notes)
        p(f"{OK}{path.relative_to(ROOT)}: " + ", ".join(f"{k} {e[k]}/{n[k]}" for k in n))
    form = qc / "qc_form.csv"
    if not form.exists():
        chay_dms("qc", "--form-template", "qc/qc_form.csv", "--manifest", args.manifest)
    else:
        p(f"{CANH} qc/qc_form.csv da co -> giu nguyen.")
    return 0


def cmd_qc(args):
    a, b = ROOT / "qc/qc_input_after.yaml", ROOT / "qc/qc_input_before.yaml"
    if not a.exists():
        p(f"{LOI}Chua co qc/qc_input_after.yaml - chay qc-nhap truoc."); return 1
    cmd = ["qc", "--input", "qc/qc_input_after.yaml", "--out", "qc/qc_summary.json"]
    if b.exists():
        cmd += ["--before", "qc/qc_input_before.yaml"]
    return chay_dms(*cmd)


# ----------------------------------------------------------------------------- gom submission
def cmd_gom(args):
    sub = ROOT / "submission"
    loi: list[str] = []
    canh: list[str] = []

    def copy(src: Path, dst: Path):
        if not src.exists():
            loi.append(f"thieu {src.relative_to(ROOT)}"); return
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            for f in src.rglob("*"):
                if f.is_file() and f.suffix.lower() not in MEDIA_EXT:
                    t = dst / f.relative_to(src); t.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, t)
        else:
            shutil.copy2(src, dst)

    md = manifest_dir(args)
    for f in ("clips.csv", "frame_map.csv"):
        copy(md / f, sub / "manifest" / f)
    for v in VONG:
        mong_doi = set(ten_task_mong_doi(args, v))
        d = ROOT / "exports" / v
        co = {z.stem for z in d.glob("*.zip")} if d.exists() else set()
        if co != mong_doi:
            loi.append(f"exports/{v}: can dung {sorted(mong_doi)}, dang co {sorted(co)}")
        dst = sub / "exports" / v
        if dst.exists():
            for old in dst.glob("*.zip"):
                if old.stem not in co:
                    canh.append(f"submission/exports/{v}/{old.name} khong con trong exports/{v} -> xoa tay neu la ban cu")
        for z in d.glob("*.zip") if d.exists() else []:
            copy(z, dst / z.name)
    copy(ROOT / "work/after", sub / "normalized")
    copy(ROOT / "reports/before", sub / "qc/before")
    copy(ROOT / "reports/after", sub / "qc/after")
    for f in ("review_log.csv", "agreement.json", "qc_form.csv", "qc_summary.json", "qc_input_before.yaml", "qc_input_after.yaml"):
        copy(ROOT / "qc" / f, sub / "qc" / f)

    # kiem noi dung
    log = doc_csv(ROOT / "qc/review_log.csv")
    ok_rows = [r for r in log if r.get("status") in REVIEW_STATUS and r.get("decision") and r.get("evidence_ref")]
    if len({r.get("issue_id") for r in ok_rows}) < 3:
        loi.append(f"review_log.csv moi co {len(ok_rows)} dong du status/decision/evidence_ref (can >= 3 flag khac nhau)")
    form = doc_csv(ROOT / "qc/qc_form.csv")
    if form:
        trong = sum(1 for r in form if not r.get("result"))
        if trong:
            canh.append(f"qc_form.csv con {trong}/{len(form)} dong chua dien 'result'")
    for f in ("README.md", "report.md"):
        t = sub / f
        if not t.exists():
            loi.append(f"thieu submission/{f}")
        elif "TODO" in t.read_text(encoding="utf-8"):
            canh.append(f"submission/{f} con chu TODO")
    media = [f for f in sub.rglob("*") if f.suffix.lower() in MEDIA_EXT]
    if media:
        loi.append("submission/ co anh/video (KHONG duoc commit): " + ", ".join(str(m.relative_to(ROOT)) for m in media[:5]))
    for z in sub.rglob("*.zip"):
        try:
            text = zipfile.ZipFile(z).read([n for n in zipfile.ZipFile(z).namelist() if n.endswith(".xml")][0]).decode("utf-8")
            if EMAIL_RE.search(text):
                loi.append(f"{z.relative_to(ROOT)} con email - chay lai 'nhan'")
        except Exception:
            loi.append(f"khong doc duoc {z.relative_to(ROOT)}")
    p("")
    for c in canh:
        p(f"{CANH} {c}")
    for l in loi:
        p(f"{LOI}{l}")
    if not loi:
        p(f"{OK}submission/ san sang. Tiep theo (PowerShell):")
        p("  git add -- submission")
        p("  git diff --cached --name-only")
        p('  git commit -m "Day 21 submission"; git push')
        p("  git tag day21-submission; git push origin day21-submission")
    return 1 if loi else 0


# ----------------------------------------------------------------------------- kiem tien do
def cmd_kiem(args):
    def has(path): return (ROOT / path).exists()
    def n_zip(v): d = ROOT / "exports" / v; return len(list(d.glob("*.zip"))) if d.exists() else 0
    videos, stills = clip_ids(args)
    steps = [
        ("Goi de da giai nen", has("data/manifests/clips.csv") and has("data/prepared"), f"{len(videos)} clip video, {len(stills)} anh that"),
        ("exports/before du 6 ZIP", n_zip("before") == 6, f"{n_zip('before')}/6"),
        ("reports/before", has("reports/before/report.html"), ""),
        ("qc/review_log.csv (Phu)", has("qc/review_log.csv"), ""),
        ("exports/after du 6 ZIP", n_zip("after") == 6, f"{n_zip('after')}/6"),
        ("reports/after", has("reports/after/report.html"), ""),
        ("exports/overlap du 2 ZIP (Phuc)", n_zip("overlap") == 2, f"{n_zip('overlap')}/2"),
        ("qc/agreement.json", has("qc/agreement.json"), ""),
        ("qc_input_before/after.yaml", has("qc/qc_input_before.yaml") and has("qc/qc_input_after.yaml"), ""),
        ("qc/qc_form.csv", has("qc/qc_form.csv"), ""),
        ("qc/qc_summary.json", has("qc/qc_summary.json"), ""),
        ("submission/README.md + report.md", has("submission/README.md") and has("submission/report.md"), ""),
    ]
    for name, done, info in steps:
        p(f"  {'[x]' if done else '[ ]'} {name}  {info}")
    s = ROOT / "qc/qc_summary.json"
    if s.exists():
        d = json.loads(s.read_text(encoding="utf-8"))
        after = d.get("after", d)
        p(f"\n  Quyet dinh hien tai: {after.get('decision')} - {'; '.join(after.get('reasons', []))}")
    return 0


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Cong cu lead Day 21 (g03)")
    ap.add_argument("--manifest", default="data/manifests", help="thu muc manifest (mac dinh data/manifests)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("nhan", help="inbox/<vong>/*.zip -> kiem + lam sach -> exports/<vong>/")
    s.add_argument("--vong", choices=VONG, required=True); s.add_argument("--inbox"); s.add_argument("--ghi-de", action="store_true")
    s = sp.add_parser("chay", help="normalize + check (before/after) hoac compare --intersect (overlap)")
    s.add_argument("--vong", choices=VONG, required=True)
    s = sp.add_parser("qc-nhap", help="nhap qc_input_before/after.yaml + qc_form.csv tu review_log")
    s.add_argument("--ghi-de", action="store_true")
    sp.add_parser("qc", help="ra quyet dinh Release/Hold/Rework -> qc/qc_summary.json")
    sp.add_parser("gom", help="gom submission/ va kiem tra")
    sp.add_parser("kiem", help="xem tien do")
    args = ap.parse_args()
    fn = {"nhan": cmd_nhan, "chay": cmd_chay, "qc-nhap": cmd_qc_nhap, "qc": cmd_qc, "gom": cmd_gom, "kiem": cmd_kiem}[args.cmd]
    sys.exit(fn(args) or 0)


if __name__ == "__main__":
    main()
