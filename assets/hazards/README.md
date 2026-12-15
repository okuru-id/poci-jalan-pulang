# Duri tanah Emerald Ruins

World 1 memakai sprite sheet `spike_trap@128.png` dari paket gratis Emerald Ruins oleh dotplays jika file sudah diimpor. Sprite 128 × 85 piksel memakai skala 0,5 sehingga tiap unit duri tetap selebar 64 unit Godot. Frame 0, 2, dan 4 mewakili fase aman, peringatan, dan aktif. Checkout tanpa sheet ini memakai sprite bawaan proyek.

Jalankan dari akar proyek untuk mengunduh sheet dari situs pembuat dan mengimpornya ke Godot.

```sh
mkdir -p third_party/emerald_ruins
curl --fail --location \
  --output third_party/emerald_ruins/spike_trap.png \
  'https://www.dotplays.com/game-assets/emerald-ruins/traps/spike_trap@128.png'
godot --headless --path . --import
```

Folder `third_party/emerald_ruins/` dikecualikan dari Git karena lisensi mengizinkan pemakaian dalam game dan membatasi distribusi ulang file aset tersendiri. Permukaan sprite di paket ini dibuat dengan bantuan AI oleh dotplays. [Sumber paket dan lisensi](https://www.dotplays.com/game-assets/emerald-ruins/#license)
