# Alur Produksi Video (Standar)

1. Siapkan folder video baru dengan menyalin template:
   cd ~/studio-video/videos
   cp -r ../_template NN-judul-video
   cd NN-judul-video

2. Jalankan ZYVO:
   zyvo

3. Gunakan mode PLAN terlebih dahulu:
   - Isi docs/brief.md (tujuan, audiens, durasi, gaya)
   - Isi/minta storyboard, script, dan asset-list
   - Jangan menulis kode animasi dulu

4. Setelah rencana disetujui, pindah ke mode BUILD:
   - Minta ZYVO membuat kode/slide animasi di folder src/
   - Pastikan aset pendukung ada di folder public/

5. Render video:
   - ZYVO menjalankan ffmpeg di Termux untuk menghasilkan file .mp4
   - Periksa hasil video, ulangi mode BUILD jika perlu revisi

6. Rapikan folder:
   - File sementara seperti .deb, .tar.xz, Packages.gz sebaiknya dihapus
   - Simpan hasil akhir dan catatan di folder proyek
