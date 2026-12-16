#!/data/data/com.termux/files/usr/bin/bash

if [ -z "$1" ]; then
  echo "Cara pakai: ~/studio-video/siapkan-video.sh NN-judul-video"
  exit 1
fi

TARGET="$HOME/studio-video/videos/$1"

if [ -d "$TARGET" ]; then
  echo "Folder videos/$1 sudah ada. Pilih nama lain."
  exit 1
fi

cp -r "$HOME/studio-video/_template" "$TARGET"
echo "[OK] Folder proyek dibuat: ~/studio-video/videos/$1"
echo "Langkah berikutnya:"
echo "  cd ~/studio-video/videos/$1 && zyvo"
