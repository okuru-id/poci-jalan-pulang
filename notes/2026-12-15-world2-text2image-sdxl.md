# Catatan sesi — World 2: generate ulang text-to-image SDXL (2026-12-15)

Tanggal: 2026-12-15 · Status: **background dipromosikan & terverifikasi screenshot**; sprite txt2img **ditolak** (tetap img2img).

## Model & proses

- Model diganti dari DreamShaper 8 (SD1.5) ke **Juggernaut XL v9** (`RunDiffusion/Juggernaut-XL-v9`, SDXL painterly) via `tools/colab/gen_bamboo_t2i.py`.
- Fix OOM yang sama dipertahankan: `AttnProcessor2_0` di UNet (diffusers 0.43), `enable_model_cpu_offload`, VAE slicing/tiling. VRAM probe ±5,4 GB di T4.
- Batch txt2img 20/20 selesai (±1 menit/aset setelah model terunduh 7 GB; unduhan pertama sempat terputus `Connection was lost` tetapi cache HF lengkap dan probe selesai sebelum putus).
- Background dibuat 1344×768 lalu di-resize ke 1920×1080; sprite digenerate di latar putih lalu alpha kasar di VM.

## Keputusan per aset (sharpness Laplacian, txt2img vs img2img)

| Aset | txt2img | img2img | Keputusan |
|---|---:|---:|---|
| bg_forest_dense_silhouettes | 13,10 | 5,91 | **txt2img** |
| bg_forest_distant_bamboo | 12,19 | 9,27 | **txt2img** |
| bg_forest_fog | 17,00 | 4,52 | **txt2img** |
| bg_forest_foreground_leaves | 14,18 | 0,28 | **txt2img** |
| bg_forest_moonlight_rays | 15,88 | 7,05 | **txt2img** |
| bg_forest_sky | 7,63 | 1,73 | **txt2img** |
| semua sprite/sheets/tileset | 6,8–34,1 | 2,4–18,1 | tetap img2img (lihat bawah) |

Sprite txt2img ditolak karena: (1) latar bukan putih polos melainkan gradien
gelap, sehingga alpha hasil `white_to_alpha` 95–100% (persegi penuh);
(2) pemotongan lokal `sprite_pipeline.remove_solid_bg_exterior` berhenti prematur
(`corner alpha==0 -> return`, baris 61) dan BFS lokal pengganti menghasilkan
artefak/potong tidak rapi; (3) beberapa hasil berupa *scene* utuh
(fallen_bamboo, tree_roots) atau bukan sheet tile yang benar (tileset jadi pola
bambu penuh). Background tidak punya masalah alpha sehingga aman dipromosikan.

## Yang dipromosikan

- 6 background bamboo_forest (`_source` + runtime) diganti versi txt2img.
  Backup versi sebelumnya: `tools/colab/backup_before_t2i_bg/`.
- Sprite/sheets/tileset tetap versi img2img v2/v3 hasil sesi sebelumnya.
- Manifest diregenerasi → QA PASSED; smoke headless World 2 exit 0;
  screenshot windowed menunjukkan parallax txt2img tampil benar di game.

## Risiko / lanjutkan

- Segitiga hitam `foreground_leaves` (mirroring ParallaxLayer) sudah tidak terlihat setelah alpha diperbaiki (lihat addendum).
- Sprite txt2img yang layak hanya bila digenerate ulang dengan latar benar-benar
  polos (mis. prompt `on pure white background, flat color, no gradient, no shadow`)
  + alpha via BFS yang benar, atau memakai model embedding/segmentasi.
- Sesi Colab `poci-t2i` dihentikan setelah sesi ini.

## Addendum — 6 background belum terlihat di World 2 (diperbaiki)

User melaporkan keenam background txt2img tidak muncul. Diagnosis:
keenam file txt2img **opaque 100%** (alpha coverage 100%), bukan layer
transparan seperti aslinya. Di tumpukan parallax, layer terdepan (`fog`, lalu
`foreground_leaves`) menutupi semua layer di belakangnya secara total —
komposit keenam layer terbukti identik dengan `foreground_leaves` saja.
Kode `_add_parallax` sendiri sudah benar merujuk keenam file.

Perbaikan:
1. Alpha kelima layer depan dibuat transparan di luar subjeknya via BFS dari
   warna latar tepi (sky tetap opaque penuh). Coverage kini: rays 34,5%,
   distant 29,1%, dense 30,3%, fog 42,1%, foreground 52,9%.
2. `godot --headless --import` dijalankan agar `.godot/imported/*.ctex`
   diperbarui (tanpa ini screenshot masih memakai cache lama).
3. Alpha per-layer di `level_world2.gd` diturunkan (rays 0,55; distant 0,75;
   dense 0,8; fog 0,45; foreground 0,35) agar gameplay tetap terbaca —
   screenshot windowed sesudahnya menunjukkan keenam layer bertumpuk di
   belakang Poci/platform dengan jelas.
Backup alpha lama: `tools/colab/backup_before_bg_alpha/`.
