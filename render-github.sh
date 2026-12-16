#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO="feriB14/studio-video"
SLUG="$1"

if [ -z "$SLUG" ]; then
  echo "Cara pakai: ~/studio-video/render-github.sh 01-proses-terbentuknya-kakbah"
  exit 1
fi

VIDEO_DIR="videos/$SLUG"
DOWNLOAD_DIR="$HOME/storage/downloads"

if [ ! -d "$DOWNLOAD_DIR" ]; then
  echo "[!] Folder Download belum bisa diakses."
  echo "Jalankan dulu: termux-setup-storage lalu izinkan."
  exit 1
fi

echo "[1/4] Memicu render di GitHub Actions untuk $VIDEO_DIR ..."
gh workflow run render.yml -R "$REPO" -f video_dir="$VIDEO_DIR"

echo "[2/4] Menunggu workflow terdaftar..."
sleep 6

RUN_ID=$(gh run list -R "$REPO" --workflow render.yml --limit 1 --json databaseId --jq '.[0].databaseId')
if [ -z "$RUN_ID" ]; then
  echo "[X] Gagal mendapatkan RUN_ID"
  exit 1
fi
echo "      Run ID: $RUN_ID"

echo "[3/4] Memantau render (tunggu sampai selesai)..."
gh run watch "$RUN_ID" -R "$REPO" --exit-status

echo "[4/4] Mengunduh video ke $DOWNLOAD_DIR ..."
TMP_DIR="$HOME/studio-video/.tmp-render"
rm -rf "$TMP_DIR"
mkdir -p "$TMP_DIR"

gh run download "$RUN_ID" -R "$REPO" -n video-render -D "$TMP_DIR"

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
FOUND=0

while IFS= read -r -d '' FILE; do
  OUTNAME="${SLUG}-${TIMESTAMP}-$(basename "$FILE")"
  mv "$FILE" "$DOWNLOAD_DIR/$OUTNAME"
  echo "[OK] Video tersimpan: $DOWNLOAD_DIR/$OUTNAME"
  FOUND=1
done < <(find "$TMP_DIR" -type f -name '*.mp4' -print0)

rm -rf "$TMP_DIR"

if [ "$FOUND" -eq 0 ]; then
  echo "[X] Tidak ada file .mp4 di artifact."
  exit 1
fi
