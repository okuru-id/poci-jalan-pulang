# Catatan sesi — World 2: perbaikan hires/detail (2026-12-15)

Tanggal: 2026-12-15 · Status: **diperbaiki & terverifikasi screenshot** (bukan playtest manual penuh).

## Keluhan & akar masalah

User: "Assets world 2 kurang hires kurang detail tidak seperti world 1."

Bukti (crop 100% + metrik):

- W1 env digambar di kanvas besar: rumah `_source` 1024×1024 → runtime 512×512;
  props 512×320 → 256×160, median sharpness 19,98.
- W2 script build menggambar dari kanvas kecil: runtime bambu 128×384, props
  128×128 — lalu batch AI v2 bekerja pada 512px dan runtime diturunkan separuh
  lagi dari `_source`. Hasilnya halus/lembut (props median sharpness 11,01).
- Background kedua dunia sama-sama 1920×1080 — bukan masalahnya di sana.

## Perbaikan

1. **`tools/colab/gen_bamboo_v3.py`** (dari v2): ukuran kerja bg 512→1024px,
   sprite di-upscale 2× sebelum img2img (sampai 768px), strength naik
   (0.32/0.42 → 0.45/0.55, sheets 0.40, tileset 0.50), steps 24→30.
   Sumber = backup pra-AI (`backup_pre_v2`). Fix OOM v2 (SDPA di UNet +
   cpu offload) dipertahankan.
2. **Seleksi per aset**: v3 batch 20/20 berhasil. Hanya pemenang yang dipromosikan
   (metrik sharpness + cek visual): `fallen_bamboo`, `glowing_mushrooms`,
   `foreground_leaves` → v3. Sisanya tetap v2 (v3 mengubah komposisi shrine/bambu/
   root_platform menjadi lebih datar — ditolak secara visual).
3. **Runtime env/props kini full-res `_source`** (tidak lagi diturunkan separuh):
   bambu 256×768, shrine 448×512, props 256–512px. Skala dekorasi di
   `level_world2.gd` dikalikan 0.5 agar ukuran tampil tidak berubah.
   Background/sheets/tileset tetap ukuran lama (tileset memang 256×192 @64px).
4. Manifest diregenerasi (`build_manifest_and_qa.py` → QA PASSED), smoke headless
   exit 0, screenshot windowed sebelum/sesudah membuktikan ketajaman naik.

Backup: `tools/colab/backup_v2_before_v3/` (v2 sebelum promosi selektif).

## Jujur soal batasnya

- Img2img dari sumber prosedural kecil punya batas detail — v3 menaikkan
  sharpness shrine 6,25→8,98, tapi tidak menyamai kerapatan garis W1 yang
  digambar langsung di 1024px.
- Perbaikan permanen = gambar ulang env/props W2 dari kanvas besar seperti
  `build_step1` (mis. bambu 512×1536, props 512px), atau text-to-image hires
  lalu rapikan alpha. Pipeline yang sama bisa dipakai ulang untuk World 3–5.
- Artefak segitiga hitam `foreground_leaves` (mirroring parallax) masih ada —
  lihat notes World 2 playable.
