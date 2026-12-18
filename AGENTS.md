# AGENTS.md — Panduan Development "Poci: Jalan Pulang"

Panduan untuk agen AI yang bekerja di repo ini. Baca dokumen ini sebelum mengubah kode atau aset.

## 1. Ringkasan Proyek

- **Game**: *Poci: Jalan Pulang* — 2D side-scrolling platformer, karakter pocong chibi Poci, dunia fantasi mistis Indonesia (cute spooky, bukan horror/gore).
- **Engine**: Godot **4.3** stable, GDScript murni (tanpa C#/.NET), renderer `gl_compatibility`.
- **Target**: Android/iOS landscape, offline, 60 FPS. Resolusi viewport proyek `1280x720`, stretch `canvas_items` / `expand` (dokumen art memakai basis 1920x1080).
- **Main scene**: `res://scenes/world1.tscn`. Tile grid 64 px.
- **Autoload**: `GameState` (`scripts/game_state.gd`) dan `AudioManager` (`scripts/audio_manager.gd`).
- **Dokumen sumber kebenaran**: `GAME_DESIGN.md`, `GAME_SYSTEM.md`, `ASSET_LIST.md`, dan catatan sesi di `notes/`. Baca bagian relevan sebelum mengerjakan fitur.

### Status konten (per Desember 2026)

- **World 1 — Kampung Sunyi & Alam Bawah** (`scripts/level_world1.gd`, 14.400 px): 6 zona permukaan + area bawah tanah; Raja Tuyul (`Tuyul.Variant.RAJA` + `raja_kepeng.gd`) sebagai bos akhir.
- **World 2 — Hutan Bambu** (`scripts/level_world2.gd`, 9.600 px): beberapa Genderuwo, dan bos **Raja Genderuwo** (`scripts/raja_genderuwo.gd`, 7 HP, 3 jurus rotasi, Fase 2 saat HP ≤ 3). Portal akhir menampilkan pesan "World 3 belum dibuat".
- Perpindahan World 1 → World 2 memakai `change_scene_to_file("res://scenes/world2.tscn")` setelah pesan selesai.

## 2. Perintah Penting

Jalankan dari root repo:

```bash
# Mainkan / uji scene langsung
godot --path .
godot --path . res://scenes/world2.tscn

# Buka editor (preview peta @tool terlihat di workspace 2D)
godot --editor --path .

# Import ulang aset setelah menambah/mengganti PNG/OGG
godot --headless --path . --import

# Smoke test cepat tanpa jendela (wajib bebas SCRIPT ERROR)
godot --headless --path . --quit-after 180 res://scenes/world2.tscn

# Export + install Android (preset "Android" di export_presets.cfg)
godot --headless --export-debug "Android" android/poci-jalan-pulang.apk && adb install -r android/poci-jalan-pulang.apk
```

- Export Android butuh `export/android/android_sdk_path` terisi di Editor Settings (di mesin ini: `~/Android/Sdk`).
- `godot --headless --path . --check-only --script <file>` **bukan** pemeriksaan valid yang baik di proyek ini: autoload tidak dimuat sehingga hasilnya gagal palsu. Gunakan smoke test scene di atas.
- Di mesin dengan display tersedia (`DISPLAY=:0`), verifikasi visual bisa dilakukan langsung: jalankan Godot windowed, cari window dengan `xdotool search --onlyvisible --name 'Poci'`, lalu tangkap dengan `import -window <id> hasil.png`.

## 3. Struktur Folder

```
scenes/            world1.tscn, world2.tscn — scene tipis, isi nyata dibangun prosedural oleh skrip level
scripts/           seluruh gameplay GDScript (player, level, enemy, boss, HUD, VFX, dll.)
assets/            aset runtime: characters/, worlds/, audio/, effects/, ui/, platforms/, fonts/, ...
assets/_source/    berkas sumber aset (di-.gdignore dan dikecualikan dari export)
resources/         shader dan resource .tres
tools/             generator aset Python/PIL dan skrip Blender (tidak diimpor Godot)
tools/colab/       skrip batch text-to-image (SDXL/diffusers) untuk aset AI — bukan untuk dijalankan lokal tanpa GPU/dependensi
notes/             catatan sesi bertanggal (YYYY-MM-DD-*.md)
art/               referensi/sketsa; di-.gdignore
tests/             saat ini kosong; belum ada test suite otomatis
android/           APK hasil export (di-.gdignore dan gitignore)
third_party/       aset lisensi pihak ketiga (mis. emerald_ruins), gitignored
```

Folder berisi file non-Godot **wajib** memiliki `.gdignore` (sudah ada di `tools/`, `notes/`, `art/`, `colab/`, `android/`, `assets/_source/`, serta folder `source`/`models` karakter tertentu). Jangan menaruh model 3D mentah (`.obj`, `.blend`), sumber besar, atau skrip Python di path yang dipindai Godot — pernah menyebabkan editor crash saat import.

## 4. Arsitektur & Konvensi Kode

### Gaya GDScript

- Gunakan **tab** untuk indentasi, tipe statis di mana praktis (`var _hp: int`, `-> void`), `class_name` PascalCase, file/fungsi/variabel snake_case.
- Nama istilah game berbahasa Indonesia (`sukma`, `spirit`, `poci`, `tuyul`, `genderuwo`) dan komentar/ pesan UI berbahasa Indonesia.
- Konstanta tuning di atas file (`const SPEED := ...`, `@export`); parameter gerak pemain khusus di `scripts/player_config.gd` (Resource).
- Semua node gameplay utama dibuat lewat kode (`Player.new()`, dsb.) dan ditambahkan ke level builder — bukan disimpan di `.tscn`.

### Level (`scripts/level_world1.gd`, `scripts/level_world2.gd`)

- `@tool` + `extends Node2D`. Peta dibangun prosedural dari konstanta (segmen tanah, platform one-way, dekorasi, spawn, checkpoint, bahaya, musuh, portal).
- **Preview editor**: `_ready()` mode editor tidak boleh membangun apa pun sebelum node masuk tree; preview dibangun dari `_process()` mode editor (fungsi `_build_editor_preview()`) dan node preview lama dibersihkan dulu sebelum rebuild. Jangan memanggil `get_viewport_rect()` tanpa guard `if not is_inside_tree(): return`.
- Setelah mengubah skrip level, uji smoke headless dan pastikan tidak ada `SCRIPT ERROR`.
- Scene `scenes/world*.tscn` sengaja minimal (satu `Node2D` + skrip). Jangan memindahkan logika besar ke `.tscn` secara manual.

### GameState & input (`scripts/game_state.gd`)

- State global: `health`/MAX_HEALTH=3, `spirit`, `sukma` (0–100, stomp +25, heal cost 33), `score`, checkpoint; signal `health_changed`, `spirit_changed`, `sukma_changed`, `score_changed`, `checkpoint_reached`.
- Aksi input didaftarkan di `_setup_input()` (jangan edit `project.godot` untuk input):
  `move_left` (A/←), `move_right` (D/→), `move_down` (S/↓), `jump` (Space/W/↑/Z), `dash` (Shift/X), `spit` (F/C/J), `rage` (R).
- Audio selalu lewat `AudioManager.play_sfx(path, volume_db, pitch)`, `play_music`, `play_ambient`; path relatif `res://assets/audio/...`.

### Fisika & combat

- Layer fisika: 1 = world, 2 = player, 3 = enemy, 4 = pickup. Ikuti pola yang ada di tiap aktor (mis. `Area2D` musuh: `collision_layer = 4`, `collision_mask = 2`; platform one-way `StaticBody2D`; sensor `Area2D` terpisah untuk bounce).
- Pemain: `Player` (`scripts/player.gd`) dengan state machine `State`, kemampuan Ghost Dash, Poci Pogo, Ludah Pocong (`poci_spit.gd`), Rage, heal tahan tombol.
- Musuh/bos: origin node = **posisi kaki**; gravitasi manual + `_check_ground()` raycast; `FrameLoader` memuat PNG bernomor berurutan `<prefix>_01.png`, `_02`, ... (berhenti di nomor pertama yang tidak ada). Jangan mengubah jumlah/nama frame tanpa menyesuaikan kode.
- Bos memancarkan sinyal `boss_engaged` / `boss_defeated` yang ditangani level (ganti musik, tampilkan pesan HUD, skor `GameState.add_score`).
- Efek sekali pakai: `VfxOnce.spawn(parent, "res://assets/effects/vfx_...", posisi, skala, fps)`.
- Teks UI/pesan memakai `Hud.show_message(teks, durasi)`.

### Bos Raja Genderuwo (World 2)

- Aset 9 animasi di `assets/characters/bosses/raja_genderuwo/` berprefiks `boss_raja_genderuwo_`: `idle`, `move`, `telegraph`, `attack_slam`, `attack_wave`, `attack_summon`, `phase_transition`, `hurt`, `defeated` (frame 512×512, telapak di y=466).
- Generator: `python3 tools/build_raja_genderuwo.py` (butuh Pillow). Rig berkanvas kerja ber-padding lalu di-fit 0.82 ke 512 px; kalau mengubah pose/ukuran, cek ulang tidak ada frame yang menyentuh tepi kanvas.
- Konstanta tampilan di `scripts/raja_genderuwo.gd`: `SPRITE_SCALE` (0.46), `_base_sprite_pos` (telapak y=466), kotak tabrakan, posisi bar HP, pusat/ukuran aura `vfx.png`.
- Jurus `SUMMON` memanggil minion `Genderuwo` biasa; palet boss mengikuti musuh Genderuwo (bulu ungu-cokelat, tanduk gading, batik emas) dengan aksen mustika amber.

## 5. Aset & Pipeline

- Penamaan file: lowercase snake_case, one-shot/bernomor `_01.png` dst., sheet berakhiran `_sheet.png`.
- Runtime ada di `assets/...`; sumber di `assets/_source/...`. Jangan hapus `assets/_source` — dipakai untuk regenerasi.
- `assets/manifest.json` mencatat inventaris aset; perbarui bila menambah/mengganti aset besar agar konsisten. `ASSET_LIST.md` adalah spesifikasi aset.
- Hardware/pipeline yang tersedia lokal: `python3` + Pillow, dan `blender` (skrip `tools/*blender*.py` memakai `bpy`/`mathutils`). Generator sprite 2D lain memakai Pillow (`PIL`), mis. `tools/build_*.py`, `tools/render_*.py`, `tools/stitch_*.py`.
- Skrip `tools/colab/*.py` adalah batch Stable Diffusion/diffusers untuk Colab (butuh GPU + dependensi yang tidak dipasang lokal). Jangan menjalankannya di mesin lokal; edit hanya jika diminta.
- Aset harus original, konsisten soft cel-shading/outline, tanpa gore/horror realistis, tanpa watermark/teks di environment.
- Godot mengimpor PNG/OGG secara otomatis; setiap file punya `.import`. Setelah mengganti aset, jalankan `godot --headless --path . --import` lalu uji scene.

## 6. Alur Kerja & Verifikasi

1. **Pahami dulu**: baca `GAME_DESIGN.md`/`GAME_SYSTEM.md` bagian terkait dan catatan terbaru di `notes/`.
2. **Implementasi kecil & terarah**: ikuti pola builder/konstanta yang sudah ada; jangan refactor besar yang tidak diminta.
3. **Verifikasi sesuai jenis perubahan**:
   - Skrip/logika: smoke test headless scene terkait (`--quit-after N`) → harus exit 0 tanpa `SCRIPT ERROR`.
   - Visual/aset: jalankan Godot windowed di `DISPLAY=:0`, screenshot jendela dengan `import -window <id>`, dan periksa gambarnya. Jangan mengklaim "sudah playtest" — nyatakan apa yang benar-benar diperiksa.
   - Jangan mengandalkan asumsi; baca ulang file setelah edit dan cek hasil nyata.
4. **Catat sesi** untuk perubahan besar: buat `notes/YYYY-MM-DD-<topik>.md` berisi apa yang dikerjakan, bukti verifikasi, dan risiko/belum terverifikasi (ikuti gaya catatan yang ada).
5. **Git**: hanya commit/push/rilis jika diminta eksplisit. Repo ini sering memiliki banyak perubahan belum ter-commit; jangan pernah `git add .`/`git reset --hard` atau membuang perubahan yang bukan milikmu. Batasi `git add` ke file yang kamu ubah.

## 7. Jebakan yang Sudah Diketahui

- **Jangan biarkan file non-Godot di folder yang diimpor** — selalu `.gdignore`. File model 3D mentah di `assets/` pernah membuat editor crash (core dump) saat import.
- **@tool editor timing**: `_ready()` dapat berjalan sebelum node di dalam scene tree → error `!is_inside_tree()` / `get_viewport_rect()`. Bangun preview dari `_process` mode editor dan guard semua akses viewport.
- **Android SDK path kosong** di Editor Settings menyebabkan export gagal dengan pesan "A valid Android SDK path is required".
- **Edit `project.godot` hanya bila perlu** (main scene, autoload, layer, display). Preferensi input ada di `GameState`, tuning gerak di `player_config.gd`.
- **Ukuran/koordinat**: tile 64 px, `GROUND_TOP = 576`, level World 1 memakai area bawah tanah (y hingga ~2432) dengan `SURFACE_KILL_Y`/`KILL_Y` berbeda; perhatikan limit kamera dan kill-Y saat menambah segmen.
- **Karakter di editor**: `scenes/world1.tscn`/`world2.tscn` tidak menampilkan karakter di viewport; hanya peta/latar yang di-preview oleh skrip `@tool`.
- **Jalankan build/tes lokal secukupnya** dan utamakan bukti ringkas (ringkas log, jangan banjiri konteks dengan output panjang).

## 8. Checklist Sebelum Selesai

- [ ] Perubahan mengikuti konvensi di atas dan tidak mengubah perilaku yang tidak diminta.
- [ ] Smoke test headless scene terkait lolos tanpa `SCRIPT ERROR`.
- [ ] Perubahan visual diverifikasi lewat screenshot bila memungkinkan; aset di-import ulang.
- [ ] `assets/` bebas file non-runtime yang tidak di-`.gdignore`.
- [ ] Catatan sesi ditambahkan untuk perubahan besar; tidak ada perubahan tak terkait yang ikut terbawa.
