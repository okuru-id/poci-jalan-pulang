# Catatan sesi — Phase 2: Pogo, Sukma, tutorial

Tanggal: 2026-12-15 · Status: terverifikasi headless (bukan playtest visual).

## Yang dikerjakan

1. **Penanda peringatan duri** (`scripts/hazard.gd`, sudah ada dari sesi sebelumnya):
   chevron jingga `∧` per ubin selama fase WARNING (0,5 dtk). Diverifikasi:
   ketiga fase muncul bergantian, chevron hanya terlihat saat WARNING,
   `is_dangerous()` benar hanya saat ACTIVE.

2. **Poci Pogo** (`scripts/bounce_platform.gd`, `Player.pogo_bounce()`):
   - Platform pantul memakai aset `platform_bounce_default/activated.png` yang sudah ada.
   - BouncePlatform = StaticBody2D (pijakan) + Area2D sensor (deteksi dari atas);
     StaticBody2D tidak punya `get_overlapping_bodies()`.
   - Panto dasar -560, menahan tombol lompat -740 (`player_config.gd`),
     bisa dirangkai, tubuh memipih sesaat (`scale` tween).
   - Dua platform di x=1560 (y=480) dan x=1840 (y=360); golden soul opsional
     di (1840, 250); rute bawah tetap aman bila gagal memantul.

3. **Sukma dari stomp** (`scripts/game_state.gd`, `scripts/tuyul.gd`):
   - `sukma` terpisah dari spirit energy; `MAX_SUKMA = 100`,
     `STOMP_SUKMA_GAIN = 25`, `HEAL_SUKMA_COST = 33`.
   - `Tuyul._defeat()` memanggil `GameState.add_sukma(25)` untuk stomp maupun dash-kill.
   - `add_sukma` cap 100; `spend_sukma` hanya berhasil bila cukup; `reset_run()` mengosongkan sukma.

4. **Pemulihan 1 hati lewat tahan ability** (`Player._handle_ability`):
   - Tombol ability di tanah: ketuk cepat = Lesat Sukma (dash),
     tahan >= `heal_hold_time` (0,6 dtk) = heal 1 hati (biaya 33) + latch
     sampai tombol dilepas, sesuai GAME_DESIGN.md Phase 2.
   - Syarat heal: di tanah, hati kurang, sukma >= 33. Pemulihan hanya
     memotong Sukma saat hati benar-benar dipulihkan (kriteria penerimaan).
   - Progres ditampilkan `HealRing` (busur cyan) mengikuti Poci di world,
     bukan HUD.

5. **Meter Sukma HUD** (`scripts/hud.gd`):
   - Di bawah hati: kapsul cyan 158x16, isi = sukma/100, penanda emas di 33,
     label "Sukma N". Counter spirit energy (mata uang) tetap seperti semula.

6. **Tutorial Kampung Sunyi** (`scripts/level_world1.gd`):
   - Papan `sign_01` + pesan HUD saat Poci lewat (sekali per papan per run):
     gerak/lompat (420), dash (480), Pogo (1520), Sukma dari Tuyul (1960),
     pulih (2980, sesudah checkpoint 2900).

## Verifikasi (headless, Godot 4.3)

- `godot --headless --path . --import` lalu `--quit-after 3/5`: tanpa error script.
- Uji mekanik: reset 0, stomp +25, cap 100, spend 33 -> 67, spend gagal bila kurang.
- Pogo: tahan lompat -740 vs dasar -560.
- Tap-vs-hold: ketuk cepat = dash (sukma utuh); tahan penuh di tanah =
  hati 2->3, sukma 67->34. Kegagalan awal pada uji ini adalah artefak cooldown dash.
- Hazard: 5 duri, semua fase teramati, chevron hanya saat WARNING.

## Belum diverifikasi / risiko

- Playtest visual: keterbacaan chevron, papan tutorial, platform pantul,
  dan ring heal saat dimainkan manusia. Jalankan `godot --path .`.
- Teks tutorial menyebut tombol keyboard; pemain mobile melihat nama yang sama
  (papan dibuat untuk keyboard). Pertimbangkan varian sentuh nanti.
- Meter Sukma masih `ColorRect` persegi (bukan kapsul), sudah cukup untuk prototipe.

## File berubah

`scripts/game_state.gd`, `scripts/player.gd`, `scripts/player_config.gd`,
`scripts/tuyul.gd`, `scripts/hud.gd`, `scripts/level_world1.gd` (ditambah),
`scripts/bounce_platform.gd` + `scripts/heal_ring.gd` (baru).
`scripts/hazard.gd` sudah berisi chevron sebelum sesi ini.
