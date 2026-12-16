#!/usr/bin/env python3
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

HOME = Path.home()
STUDIO = HOME / "studio-video"
TEMPLATE = STUDIO / "_template"
VIDEOS = STUDIO / "videos"
REPO = "feriB14/studio-video"
WORKFLOW = "render.yml"
ARTIFACT = "video-render"


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:40] or "video-baru"


def find_or_create_folder(slug: str) -> Path:
    """Cari folder yang sudah ada dengan slug sama; jika tidak ada, buat nomor baru."""
    VIDEOS.mkdir(parents=True, exist_ok=True)
    # Cari folder yang berakhiran -slug
    for p in VIDEOS.iterdir():
        if p.is_dir() and p.name.endswith(f"-{slug}"):
            return p

    nums = []
    for p in VIDEOS.iterdir():
        if p.is_dir():
            m = re.match(r"^(\d+)-", p.name)
            if m:
                nums.append(int(m.group(1)))
    nxt = (max(nums) + 1) if nums else 1
    folder = f"{nxt:02d}-{slug}"
    return VIDEOS / folder


def run(cmd, cwd=None, check=True):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, check=check)


def ask_form():
    print("\n=== Form Video Baru ===")
    judul = input("Judul/Topik (wajib): ").strip()
    if not judul:
        print("Judul tidak boleh kosong.")
        sys.exit(1)
    durasi = input("Durasi [45-60 detik]: ").strip() or "45-60 detik"
    platform = input("Platform [9:16 Reels/Shorts]: ").strip() or "9:16 Reels/Shorts"
    gaya = input("Gaya visual [bersih, edukatif, abstrak/vektor]: ").strip() or "bersih, edukatif, abstrak/vektor"

    print("\n=== Ringkasan ===")
    print(f"Judul    : {judul}")
    print(f"Durasi   : {durasi}")
    print(f"Platform : {platform}")
    print(f"Gaya     : {gaya}")
    lanjut = input("Lanjut buat video? (y/N): ").strip().lower()
    if lanjut != "y":
        print("Dibatalkan.")
        sys.exit(0)
    return judul, durasi, platform, gaya


def pick_ai_cli():
    for name in ("zyvo", "opencode"):
        if shutil.which(name):
            return name
    print("zyvo/opencode tidak ditemukan di PATH.")
    sys.exit(1)


def main():
    judul, durasi, platform, gaya = ask_form()
    slug = slugify(judul)
    project_dir = find_or_create_folder(slug)
    folder = project_dir.name

    print(f"\n[1/5] Proyek: videos/{folder}")
    if not project_dir.exists():
        print("      Menyalin template...")
        shutil.copytree(TEMPLATE, project_dir)
    else:
        print("      Folder sudah ada, melanjutkan tanpa membuat duplikat.")

    prompt = f"""Mode BUILD. Langsung kerjakan semuanya tanpa bertanya dan tanpa menunggu persetujuan.

Judul/Topik video: {judul}
Durasi: {durasi}
Platform: {platform}
Gaya visual: {gaya}

WAJIB patuhi AGENTS.md di folder ini dan aturan di ../../_master/aturan-render.md.
Tugas:
1. Lengkapi docs/brief.md, docs/storyboard.md, docs/script.md, docs/asset-list.md dalam Bahasa Indonesia.
   - 5-6 scene sesuai durasi.
   - Jika menyangkut tokoh/agama, jangan tampilkan makhluk hidup secara figuratif.
2. Buat src/build_video.py yang membaca docs/ lalu merender video memakai Python + ffmpeg.
   - Wajib memakai src/tts_fallback.py (generate_vo) per scene:
     fallback 4 tingkat: edge-tts -> gTTS -> Piper -> senyap + subtitle.
   - File sementara di /tmp atau TMPDIR, JANGAN di folder proyek.
   - Jangan unduh .deb/.tar.xz/Packages.gz ke folder proyek.
   - Hasil akhir satu file MP4 di folder proyek.
3. Cek sintaks dengan: python -m py_compile src/build_video.py
4. LARANGAN: JANGAN menjalankan build_video.py / render_scene / ffmpeg / uji frame di Termux.
   Render hanya dilakukan di GitHub Actions.
Setelah file selesai dan sintaks valid, BERHENTI dan laporkan hasil."""

    ai = pick_ai_cli()
    print(f"\n[2/5] Meminta AI ({ai}) menyusun dokumen & kode video...")

    max_retries = 2
    for attempt in range(1, max_retries + 1):
        cmd = [ai, "run", "--agent", "build", "--dangerously-skip-permissions", prompt]
        r = run(cmd, cwd=project_dir, check=False)
        if r.returncode == 0:
            break
        print(f"[!] Percobaan {attempt}/{max_retries} gagal (kode {r.returncode}).")
        if attempt < max_retries:
            print("    Mencoba ulang di folder yang sama...")
            time.sleep(5)
    else:
        print("AI gagal setelah beberapa percobaan. Periksa koneksi/kuota/model Gemini/Groq.")
        sys.exit(1)

    print("\n[3/5] Commit & push ke GitHub...")
    run(["git", "add", "."], cwd=STUDIO)
    diff = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=STUDIO)
    if diff.returncode == 0:
        print("[!] Tidak ada perubahan baru untuk di-commit (mungkin sudah tersimpan).")
    else:
        run(["git", "commit", "-m", f"Tambah/update video: {folder}"], cwd=STUDIO)
        run(["git", "push"], cwd=STUDIO)

    print("\n[4/5] Render di GitHub Actions & unduh MP4...")
    video_dir = f"videos/{folder}"
    run(["gh", "workflow", "run", WORKFLOW, "-R", REPO, "-f", f"video_dir={video_dir}"])
    time.sleep(6)

    out = subprocess.check_output(
        ["gh", "run", "list", "-R", REPO, "--workflow", WORKFLOW, "--limit", "1", "--json", "databaseId"],
        text=True,
    )
    runs = json.loads(out)
    if not runs:
        print("Gagal mendapatkan RUN_ID.")
        sys.exit(1)
    run_id = runs[0]["databaseId"]
    print("Run ID:", run_id)
    run(["gh", "run", "watch", str(run_id), "-R", REPO, "--exit-status"])

    tmp = STUDIO / ".tmp-render"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    run(["gh", "run", "download", str(run_id), "-R", REPO, "-n", ARTIFACT, "-D", str(tmp)])

    download_dir = HOME / "storage" / "downloads"
    if not download_dir.exists():
        print("[!] Folder Download belum bisa diakses; menyimpan di folder proyek.")
        download_dir = project_dir

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    found = 0
    for mp4 in tmp.rglob("*.mp4"):
        dest = download_dir / f"{folder}-{stamp}-{mp4.name}"
        shutil.move(str(mp4), str(dest))
        print("[OK] Video tersimpan:", dest)
        found += 1
    shutil.rmtree(tmp, ignore_errors=True)

    if not found:
        print("[X] Tidak ada file .mp4 di artifact.")
        sys.exit(1)

    print("\n[5/5] Selesai!")


if __name__ == "__main__":
    main()
