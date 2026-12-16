# Template Proyek Video Motion Graphic

## Cara Membuat Video Baru
1. Masuk ke folder videos:
   cd ~/studio-video/videos
2. Copy template dengan nama folder baru:
   cp -r ../_template NN-judul-video
3. Masuk ke folder video tersebut:
   cd NN-judul-video
4. Jalankan ZYVO:
   zyvo

## Alur Kerja di ZYVO
1. Mode PLAN: isi docs/brief.md, storyboard.md, script.md, asset-list.md
2. Minta ZYVO menyusun rencana berdasarkan brief
3. Setelah rencana disetujui, pindah ke Mode BUILD
4. Minta ZYVO membuat kode/slide video di folder src/
5. Render video memakai ffmpeg di Termux
6. Hasil video berupa file .mp4 di folder proyek

## Isi Folder
- docs/   : brief, storyboard, script, daftar aset
- public/ : gambar, ikon, musik, klip pendukung
- src/    : kode animasi / slide yang dibuat ZYVO
