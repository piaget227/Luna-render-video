# Luna Render Video

Repository khusus untuk render video Piagget bersama Luna menggunakan GitHub Actions dan FFmpeg.

## Cara kerja

1. Buat folder project di `projects/<nama-project>/`.
2. Masukkan klip video (`.mp4`, `.mov`, `.webm`, `.mkv`) atau gambar (`.jpg`, `.jpeg`, `.png`, `.webp`).
3. Tambahkan audio opsional (`.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`).
4. Jalankan workflow **Render Video** dari tab **Actions**, atau push perubahan ke folder `projects/`.
5. Unduh hasil render dari artifact **rendered-video** pada run workflow tersebut.

Video dirender vertikal 1080×1920, 30 fps. Klip dan gambar diurutkan berdasarkan nama file, jadi gunakan nama seperti `01.mp4`, `02.mp4`, dan seterusnya.

Project `projects/example/` belum berisi media. Jika dijalankan, workflow akan membuat video tes 5 detik untuk memastikan pipeline render bekerja.

## Catatan privasi

Repository ini publik. Jangan mengunggah aset pribadi, dokumen sensitif, token, kata sandi, atau file yang tidak ingin dilihat orang lain.
