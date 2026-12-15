# Catatan sesi — Batch Colab bamboo_forest: perbaikan OOM (2026-12-15)

Tanggal: 2026-12-15 · Status: **selesai** — 20/20 aset lolos, terpromosikan ke `_source` + runtime, manifest & QA diperbarui. Bukan playtest visual.

## Akar masalah (dari `gen.log` sesi sebelumnya)

Semua 20 job gagal: `CUDA out of memory. Tried to allocate 1110.38 GiB` (bg 1920px)
dan `91.12 GiB` bahkan untuk sprite 256px. Bukan soal ukuran gambar — matriks
atensi `[seq, seq]` dibangun penuh karena `enable_attention_slicing(slice_size=1)`
tidak pernah mengaktifkan jalur slicing di diffusers yang terpasang. Fragmentasi
allocator juga tercatat (9,57 GiB "reserved but unallocated").

## Perbaikan (`tools/colab/gen_bamboo_v2.py`)

1. **SDPA flash attention** — `pipe.unet.set_attn_processor(AttnProcessor2_0())`.
   Catatan: di diffusers 0.43 `set_attn_processor` ada di **UNet**, bukan di
   pipeline (`pipe.set_attn_processor` → `AttributeError`).
2. **CPU offload per-blok** — `pipe.enable_model_cpu_offload()`.
3. **VAE slicing + tiling** tetap dipakai.
4. **Ukuran kerja dibatasi**: bg 1920px → 512px; sprite >512px → 512px.
5. `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
6. `generator=` eksplisit menggantikan argumen `seed=` usang.

Hasil probe: sprite kecil & bg sama-sama selesai, memori GPU puncak **1,84 GB**.

## Cara menjalankan (sesi baru, karena slot GPU dibatasi)

```bash
colab stop -s poci-assets                 # bebas slot dari sesi lama
colab new -s poci-bamboo2 --gpu T4
# buat /content/in/bamboo, /content/in/tilesets, /content/out/.. (mkdir via exec)
colab upload -s poci-bamboo2 tools/colab/gen_bamboo_v2.py /content/gen_bamboo_v2.py
# upload 19 aset bamboo_forest + tileset_forest_terrain dari assets/_source/
colab exec -s poci-bamboo2 -f gen_bamboo_v2.py   # atau jalankan di background + log
colab download -s poci-bamboo2 /content/out/bamboo/<nama>.png tools/colab/out/bamboo/<nama>.png
```

Alur promosi lokal (scripted, sekali jalan):

1. Backup aset lama (kedua sisi) ke `tools/colab/backup_pre_v2/`.
2. Hasil Colab menimpa `assets/_source/**` apa adanya (ukuran tidak berubah).
3. Runtime diturunkan dengan **ukuran persis seperti semula** — pola ini mengikuti
   `build_step4_worlds_2_to_5.py::save_w(..., rt_size)`: bg & sheets tetap,
   sprite runtime = ½ `_source`, tileset = ¼ `_source`.
4. Regenerasi: `python3 assets/_source/build_manifest_and_qa.py` → **QA PASSED**
   (4.509 aset runtime terdaftar di `assets/manifest.json`).

## Hasil visual (dibandingkan dengan sumber prosedural datar)

- `env_forest_bamboo_01/02`: dari batang lurus polos → bambu bertekstur dengan
  simpul & tali.
- `env_forest_shrine`: dari kotak cokelat → kuil batu berlumut dengan pintu bercahaya.
- `bg_forest_sky`: gradien datar → langit malam painterly dengan bulan & punggung bukit.
- `env_forest_firefly_cluster`: blob kuning pucat → empat bola cahaya hangat.
- `tileset_forest_terrain`: ubin polos → detail daun & retakan.
- Alpha semua aset terjaga (sky 100% memang layer penuh); ukuran file naik
  ±10–40× (Prosedural datar → painterly) — benar secara visual, bukan kerusakan.
- Catatan: `env_forest_bamboo_02` warnanya sedikit lebih kuning dari 01
  (seed berbeda) — dapat diterima, atau hasilkan ulang bila mengganggu.

## File berubah sesi ini

- `tools/colab/gen_bamboo_v2.py` (baru), `tools/colab/gen_bamboo.py` + `gen.log`
  (asli dari VM sesi sebelumnya), `tools/colab/backup_pre_v2/` (backup).
- 20 aset `bamboo_forest` + `tileset_forest_terrain` di `assets/_source/**`
  dan `assets/**` (runtime).
- `assets/manifest.json` (regenerasi).
- Sesi Colab `poci-assets` dihentikan; `poci-bamboo2` masih aktif (T4) —
  hentikan dengan `colab stop -s poci-bamboo2` bila tidak dipakai.

## Belum diverifikasi / risiko

- Belum playtest visual di Godot (hanya headless + pemeriksaan gambar).
- 357 perubahan git pra-sesi (294 modified + 63 untracked) masih belum ter-commit.
- Dunia berikutnya menurut `GAME_SYSTEM.md` §13/§28: **World 3 Pemakaman Tua**
  (sudah ada `assets/_source/environments/cemetery/` + `tileset_cemetery_terrain`),
  lalu World 4 Candi Terlarang & World 5 Alam Arwah — pipeline yang sama bisa dipakai ulang.
