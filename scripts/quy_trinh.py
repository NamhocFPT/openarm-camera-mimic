"""Quy trình làm việc có phê duyệt. Xem docs/quy_trinh.md.

  python scripts/quy_trinh.py caidat nam             cài một lần trên mỗi máy
  python scripts/quy_trinh.py tao "ten y tuong"      tạo plan nháp từ mẫu
  python scripts/quy_trinh.py trangthai              xem mọi plan đang ở bước nào
  python scripts/quy_trinh.py duyet NAM-001          CHỈ CON NGƯỜI: duyệt plan
  python scripts/quy_trinh.py tuchoi NAM-001         CHỈ CON NGƯỜI: từ chối plan
  python scripts/quy_trinh.py log NAM-001 "đã làm gì" ghi một việc vừa làm
  python scripts/quy_trinh.py ketqua NAM-001         tạo file kết quả test từ mẫu
  python scripts/quy_trinh.py nghiemthu NAM-001      CHỈ CON NGƯỜI: nghiệm thu
  python scripts/quy_trinh.py nhatky                 tổng hợp nhật ký hôm nay
"""
import csv
import datetime
import hashlib
import pathlib
import re
import subprocess
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
MAU, PLAN, KETQUA, NHATKY, SO = (DOCS / d for d in ("mau", "plan", "ket_qua", "nhat_ky", "so_ghi"))
CAN_PLAN = ("src/", "scripts/", ".githooks/", ".claude/", "docs/mau/", "docs/quy_trinh.md",
            "AGENTS.md", "CLAUDE.md", "requirements.txt", "kiem_tra.py", "README.md")
TRONG = "CẦN ĐIỀN"
DAU, CUOI = "<!-- TỰ ĐỘNG: bắt đầu -->", "<!-- TỰ ĐỘNG: kết thúc -->"


def dung(loi):
    raise SystemExit(f"DỪNG: {loi}")


def git(*args, check=True):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True, text=True)
    if check and r.returncode:
        dung(r.stderr.strip())
    return r.stdout.strip()


def ten():
    return git("config", "quytrinh.ten", check=False) or dung("chưa cài. Chạy: python scripts/quy_trinh.py caidat <tên>")


def gio():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def doc_so(loai):
    rows = []
    for f in sorted(SO.glob(f"{loai}_*.csv")):
        with f.open(encoding="utf-8", newline="") as h:
            rows += list(csv.DictReader(h))
    return rows


def ghi_so(so, /, **dong):
    SO.mkdir(parents=True, exist_ok=True)
    f = SO / f"{so}_{ten()}.csv"
    moi = not f.exists()
    with f.open("a", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, dong)
        if moi:
            w.writeheader()
        w.writerow(dong)


def tim(thu_muc, ma):
    f = next(iter(thu_muc.glob(f"{ma}_*.md")), None)
    return f


def plan_cua(ma):
    return tim(PLAN, ma) or dung(f"không có plan {ma}")


def bam(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16]


def trang_thai(ma):
    f = plan_cua(ma)
    dong = [r for r in doc_so("phe_duyet") if r["plan"] == ma]
    if not dong:
        return "Nháp" if TRONG in f.read_text(encoding="utf-8") else "Chờ duyệt"
    cuoi = dong[-1]
    if cuoi["loai"] == "tuchoi":
        return "Từ chối"
    if cuoi["bam_plan"] != bam(f):
        return "Plan đã đổi, phải duyệt lại"
    if cuoi["loai"] == "nghiemthu":
        return "Đã nghiệm thu"
    kq = tim(KETQUA, ma)
    if kq and TRONG not in kq.read_text(encoding="utf-8"):
        return "Chờ nghiệm thu"
    return "Đã duyệt"


def chi_nguoi(ma, viec):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        dung(f"'{viec}' chỉ con người được làm, trong Terminal của mình. Agent phải dừng và chờ.")
    if input(f"Bạn đã đọc và muốn {viec} {ma}? Gõ lại mã plan để xác nhận: ").strip() != ma:
        dung("mã không khớp, chưa ghi gì")
    return input("Ghi chú (Enter để bỏ qua): ").strip()


def quyet(ma, loai, viec):
    f, tt = plan_cua(ma), trang_thai(ma)
    if loai == "duyet" and tt not in ("Chờ duyệt", "Từ chối", "Plan đã đổi, phải duyệt lại"):
        dung(f"{ma} đang ở trạng thái '{tt}', không duyệt được")
    if loai == "duyet" and TRONG in f.read_text(encoding="utf-8"):
        dung(f"plan còn chỗ '{TRONG}'")
    if loai == "nghiemthu" and tt != "Chờ nghiệm thu":
        dung(f"{ma} đang ở trạng thái '{tt}', chưa đủ kết quả test để nghiệm thu")
    ghi_chu = chi_nguoi(ma, viec)
    ghi_so("phe_duyet", thoi_gian=gio(), plan=ma, loai=loai, nguoi=git("config", "user.name", check=False),
           bam_plan=bam(f), ghi_chu=ghi_chu)
    print(f"{ma}: {trang_thai(ma)}")


def tao(tieu_de):
    slug = unicodedata.normalize("NFD", tieu_de.lower().replace("đ", "d")).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "_", slug).strip("_")[:40] or dung("tên ý tưởng trống")
    PLAN.mkdir(parents=True, exist_ok=True)
    so = [int(f.name.split("_")[0].split("-")[1]) for f in PLAN.glob(f"{ten().upper()}-*_*.md")]
    ma = f"{ten().upper()}-{max(so, default=0) + 1:03d}"
    f = PLAN / f"{ma}_{slug}.md"
    f.write_text(dien(MAU / "plan.md", ma, tieu_de), encoding="utf-8")
    print(f"Đã tạo {f.relative_to(ROOT)}. Điền hết chỗ '{TRONG}', rồi chờ người duyệt.")


def dien(mau, ma, tieu_de):
    return (mau.read_text(encoding="utf-8").replace("{{MA}}", ma).replace("{{TEN}}", tieu_de)
            .replace("{{NGAY}}", gio()[:10]).replace("{{NGUOI}}", git("config", "user.name", check=False)))


def ketqua(ma):
    if trang_thai(ma) not in ("Đã duyệt", "Chờ nghiệm thu"):
        dung(f"{ma} chưa được duyệt")
    KETQUA.mkdir(parents=True, exist_ok=True)
    f = KETQUA / plan_cua(ma).name
    if f.exists():
        dung(f"{f.relative_to(ROOT)} đã có, sửa trực tiếp file đó")
    tieu_de = re.sub(r"^#\s*\S+:\s*", "", plan_cua(ma).read_text(encoding="utf-8").splitlines()[0])
    f.write_text(dien(MAU / "ket_qua.md", ma, tieu_de), encoding="utf-8")
    print(f"Đã tạo {f.relative_to(ROOT)}")


def log(ma, noi_dung):
    if trang_thai(ma) not in ("Đã duyệt", "Chờ nghiệm thu", "Đã nghiệm thu"):
        dung(f"{ma} đang ở trạng thái '{trang_thai(ma)}', chưa được phép làm")
    ghi_so("viec", thoi_gian=gio(), plan=ma, ai="nguoi" if sys.stdin.isatty() else "agent", noi_dung=noi_dung)
    print("Đã ghi log")


def moi_plan():
    return sorted(f.name.split("_")[0] for f in PLAN.glob("*-*_*.md"))


def nhatky():
    ngay = gio()[:10]
    NHATKY.mkdir(parents=True, exist_ok=True)
    f = NHATKY / f"{ngay}_{ten()}.md"
    if not f.exists():
        f.write_text(dien(MAU / "nhat_ky.md", "", ""), encoding="utf-8")
    phan = ["### Plan", "", "| Plan | Trạng thái |", "|---|---|"]
    phan += [f"| [{plan_cua(m).stem}](../plan/{plan_cua(m).name}) | {trang_thai(m)} |" for m in moi_plan()] or ["| Chưa có | |"]
    for tieu_de, loai, dong in [
            ("Phê duyệt hôm nay", "phe_duyet", lambda r: f"{r['loai']} {r['plan']}, {r['nguoi']}. {r['ghi_chu']}"),
            ("Việc đã làm hôm nay", "viec", lambda r: f"[{r['plan']}] ({r['ai']}) {r['noi_dung']}")]:
        rows = [f"- {r['thoi_gian'][11:]} {dong(r)}".rstrip(" .") for r in doc_so(loai) if r["thoi_gian"].startswith(ngay)]
        phan += ["", f"### {tieu_de}", "", *(rows or ["- Không có"])]
    commits = git("log", f"--since={ngay} 00:00", "--format=- `%h` %s", check=False)
    phan += ["", "### Commit hôm nay", "", commits or "- Không có"]
    chu = f.read_text(encoding="utf-8")
    if DAU not in chu or CUOI not in chu:
        dung(f"{f.name} thiếu dấu mốc tự động, không sửa để khỏi mất nội dung")
    f.write_text(chu[:chu.index(DAU) + len(DAU)] + "\n" + "\n".join(phan) + "\n" + chu[chu.index(CUOI):], encoding="utf-8")
    con = chu.count(TRONG)
    print(f"Đã cập nhật {f.relative_to(ROOT)}" + (f". Còn {con} chỗ cần điền." if con else ""))


def muc(chu, tieu_de):
    m = re.search(rf"^## {re.escape(tieu_de)}\n(.*?)(?=^## |\Z)", chu, re.M | re.S)
    return re.findall(r"^- `([^`]+)`", m.group(1), re.M) if m else []


def kiemtra(file_loi_nhan):
    """Chạy tự động khi commit: đổi code phải có plan đã duyệt, xóa file phải có trong plan."""
    if subprocess.run(["git", "cat-file", "-e", "HEAD:scripts/quy_trinh.py"], cwd=ROOT, capture_output=True).returncode:
        return                                  # lần commit đầu, quy trình chưa có trong repo
    doi, xoa = [], []
    for dong in git("diff", "--cached", "--name-status", "--no-renames").splitlines():
        kieu, duong_dan = dong.split("\t", 1)
        (xoa if kieu == "D" else doi).append(duong_dan)
    doi = [d for d in doi if d.startswith(CAN_PLAN)]
    if not doi and not xoa:
        return
    ma = re.findall(r"\[([A-Z]+-\d{3})\]", pathlib.Path(file_loi_nhan).read_text(encoding="utf-8"))
    if not ma:
        dung("commit này đổi code hoặc xóa file nên phải ghi mã plan, ví dụ: [NAM-001] thêm bộ lọc")
    duoc_sua, duoc_xoa = [], []
    for m in ma:
        if trang_thai(m) not in ("Đã duyệt", "Chờ nghiệm thu", "Đã nghiệm thu"):
            dung(f"{m} đang ở trạng thái '{trang_thai(m)}', chưa được duyệt")
        chu = plan_cua(m).read_text(encoding="utf-8")
        duoc_sua += muc(chu, "File được tạo hoặc sửa")
        duoc_xoa += muc(chu, "File được xóa")
    sai = [d for d in doi if d not in duoc_sua] + [f"{x} (xóa)" for x in xoa if x not in duoc_xoa]
    if sai:
        dung("ngoài phạm vi plan đã duyệt:\n  " + "\n  ".join(sai))


def caidat(ten_ngan):
    if not re.fullmatch(r"[a-z]+", ten_ngan):
        dung("tên ngắn chỉ gồm chữ thường không dấu, ví dụ: nam")
    git("config", "quytrinh.ten", ten_ngan)
    git("config", "core.hooksPath", ".githooks")
    (ROOT / ".githooks/commit-msg").chmod(0o755)
    for d in (PLAN, KETQUA, NHATKY, SO):
        d.mkdir(parents=True, exist_ok=True)
    print(f"Đã cài cho '{ten_ngan}'. Plan sẽ có mã {ten_ngan.upper()}-001, {ten_ngan.upper()}-002, ...")


def main():
    lenh, *a = sys.argv[1:] or ["giup"]
    bang = {"caidat": (caidat, 1), "tao": (tao, 1), "ketqua": (ketqua, 1), "log": (log, 2), "nhatky": (nhatky, 0),
            "kiemtra": (kiemtra, 1), "duyet": (lambda m: quyet(m, "duyet", "duyệt"), 1),
            "tuchoi": (lambda m: quyet(m, "tuchoi", "từ chối"), 1),
            "nghiemthu": (lambda m: quyet(m, "nghiemthu", "nghiệm thu"), 1),
            "trangthai": (lambda: print("\n".join(f"{m}  {trang_thai(m)}" for m in moi_plan()) or "Chưa có plan"), 0)}
    if lenh not in bang or len(a) != bang[lenh][1]:
        raise SystemExit(__doc__)
    bang[lenh][0](*a)


if __name__ == "__main__":
    main()
