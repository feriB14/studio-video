#!/data/data/com.termux/files/usr/bin/bash

echo "=== Cek Lingkungan Render ==="

if command -v ffmpeg >/dev/null 2>&1; then
  echo "[OK] ffmpeg tersedia: $(ffmpeg -version | head -n 1)"
else
  echo "[X] ffmpeg belum terpasang. Jalankan: pkg install ffmpeg"
fi

if command -v python >/dev/null 2>&1; then
  echo "[OK] python tersedia: $(python --version 2>&1)"
else
  echo "[!] python tidak ditemukan (opsional jika ZYVO pakai Node/slide)"
fi

if command -v node >/dev/null 2>&1; then
  echo "[OK] node tersedia: $(node --version 2>&1)"
else
  echo "[!] node tidak ditemukan (opsional)"
fi

echo "=== Lokasi Sementara ==="
echo "TMPDIR: ${TMPDIR:-/tmp}"
