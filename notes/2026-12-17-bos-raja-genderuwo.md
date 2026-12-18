# Catatan sesi — Bos World 2 menjadi Raja Genderuwo (2026-12-17)

Tanggal: 2026-12-17 · Status: **terverifikasi visual di Godot + smoke test headless**, belum playtest manual penuh.

## Yang dikerjakan

- Identitas bos World 2 diganti dari Penjaga Hutan Bambu menjadi **Raja Genderuwo** (tampilan visual + nama; mekanik 7 HP, 3 jurus rotasi, Fase 2 tidak berubah).
- `tools/build_raja_genderuwo.py` baru: raksasa berbulu ungu-cokelat selaras musuh Genderuwo — tanduk gading melengkung, mahkota emas berpermata amber, mata amber menyala, taring bawah besar, janggut bulu, mantel bulu lebat, selempang + kain batik kerajaan, gelang emas, cakar gading, dan gada perang berinti mustika amber. 9 animasi dengan jumlah frame sama (idle 6, move 6, telegraph 4, attack_slam 6, attack_wave 6, attack_summon 6, phase_transition 6, hurt 4, defeated 8).
- Aset baru di `assets/characters/bosses/raja_genderuwo/` (prefiks `boss_raja_genderuwo_`), termasuk `vfx.png` rune berlian baru, portrait, concept, arena_deco.
- Skrip `scripts/boss_penjaga_hutan.gd` di-rename menjadi `scripts/raja_genderuwo.gd` (`class_name RajaGenderuwo`); warna aura, bar HP, dan gelombang diubah ke amber/merah-oranye. `scripts/level_world2.gd` memakai kelas baru dan pesan "Raja Genderuwo terbangun!/dikalahkan!".
- Aset lama `penjaga_hutan_bambu` dan generator lama dihapus; entri `assets/manifest.json` (130 entri) diperbarui ke nama baru. `AGENTS.md` dan `GAME_SYSTEM.md` disesuaikan.

## Verifikasi

- Generator: 65 PNG dibuat; cek batas kanvas semua 52 frame animasi → 0 frame menyentuh tepi.
- Preview windowed Godot (`DISPLAY=:0`, screenshot via `import`): bos tampil utuh dan proporsional di samping Poci; preview tempur (hurt, telegraph, gelombang, slam, summon) berjalan tanpa SCRIPT ERROR.
- `godot --headless --path . --import` sukses; smoke test `godot --headless --path . --quit-after 180 res://scenes/world2.tscn` exit 0 tanpa SCRIPT ERROR.

## Risiko / belum terverifikasi

- Belum playtest manual penuh (ritme jurus, tabrakan kotak baru 112×172 di arena asli).
- Preview tempur memakai scene uji sementara (`scenes/_boss_preview.tscn`) yang sudah dihapus setelah verifikasi.
