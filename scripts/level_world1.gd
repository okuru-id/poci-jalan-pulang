@tool
extends Node2D
## World 1 - Kampung Sunyi dan Alam Bawah.
## Peta 14.400 px (225 kolom x 64 px): Gerbang Desa, Sawah Kabut, Pasar Tuyul,
## Bukit Kentongan, Kebun Bambu, Batas Desa. Tiga cabang opsional:
## Loteng Sawah (atas), Alam Bawah / Roda Air lewat dua sumur, dan Bukit Gema (atas).
## Platform kayu bersifat one-way dan bisa ditembus ke bawah dengan S/Bawah + Spasi.

const TILE := 64
const GROUND_TOP := 576.0
const LEVEL_WIDTH := 14400.0
const LEVEL_TOP := -220.0
const LEVEL_BOTTOM := 2432.0
const BOTTOM_ROW := 42
const KILL_Y := 2600.0
const SURFACE_KILL_Y := 1320.0
const CAVE_CEILING := 17
const CAVE_LEFT := 72 * TILE
const CAVE_RIGHT := 155 * TILE
const SHAFTS := [4768, 9760]
const SHAFT_TOP_Y := 640.0
const SHAFT_STEP_Y := 104.0
const SHAFT_STEPS := 10
const CAVE_SCROLL := 0.35
const CAVE_BLEND := preload("res://resources/village_cave_blend.gdshader")

const BG := "res://assets/worlds/world-1-village/backgrounds/bg_village_"
const PROPS := "res://assets/worlds/world-1-village/props/env_village_"
const ENVS := "res://assets/worlds/world-1-village/environments/env_village_"
const FOREST_PROPS := "res://assets/worlds/world-2-bamboo_forest/props/env_forest_"
const FOREST_ENVS := "res://assets/worlds/world-2-bamboo_forest/environments/env_forest_"
const PLATFORMS := "res://assets/platforms/"
const TERRAIN_TEX := "res://assets/worlds/world-1-village/tilesets/tileset_village_terrain.png"
const STALACTITES := preload("res://assets/worlds/world-1-village/tilesets/tileset_village_stalactites.png")
const GRASS_OVERHANG := 10.0 # Ujung daun di atas garis pijakan, dalam piksel.
const GRASS_TILES := [Vector2i(1, 0), Vector2i(4, 0), Vector2i(5, 0)]
const SOIL_TILES := [Vector2i(1, 1), Vector2i(4, 2), Vector2i(5, 2)]
const GRASS_PATTERN := [0, 1, 0, 0, 2, 0, 1, 0, 1, 0, 0, 2, 0]
const SOIL_PATTERN := [0, 1, 0, 2, 0, 1, 2, 0, 1, 0, 2]
const MUSIC := "res://assets/audio/music/music_world_village.ogg"
const AMBIENT := "res://assets/audio/ambient/ambient_village_night.ogg"

const SPAWN := Vector2(120.0, GROUND_TOP - 36.0)

const ZONE_NAMES := ["Gerbang Desa", "Sawah Kabut", "Pasar Tuyul", "Bukit Kentongan", "Kebun Bambu", "Batas Desa"]
const ZONE_WIDTH := 2400.0

# [kolom awal, kolom akhir inklusif, baris permukaan, batas bawah eksklusif].
# Kolom 23-24 dan 46-47 adalah celah lompat; kolom 72-76 (sumur barat) dan
# 150-154 (sumur timur) dibiarkan terbuka untuk turun ke Alam Bawah.
const GROUND_SEGMENTS := [
	[0, 22, 9, BOTTOM_ROW],       # Gerbang Desa barat (x 0..1472, y 576)
	[25, 38, 9, BOTTOM_ROW],      # Gerbang Desa timur (x 1600..2496, y 576)
	[39, 45, 11, BOTTOM_ROW],     # Sawah Kabut barat (x 2496..2944, y 704)
	[48, 60, 11, BOTTOM_ROW],     # Sawah Kabut tengah (x 3072..3904, y 704)
	[61, 71, 9, BOTTOM_ROW],      # Sawah Kabut timur (x 3904..4608, y 576)
	[77, 113, 9, CAVE_CEILING],   # Pasar Tuyul (x 4928..7296, y 576)
	[114, 119, 7, CAVE_CEILING],  # Bukit Kentongan bawah (x 7296..7680, y 448)
	[120, 126, 5, CAVE_CEILING],  # Bukit Kentongan puncak (x 7680..8128, y 320)
	[127, 133, 7, CAVE_CEILING],  # Bukit Kentongan turun (x 8128..8576, y 448)
	[134, 149, 9, CAVE_CEILING],  # Kaki bukit (x 8576..9600, y 576)
	[155, 224, 9, BOTTOM_ROW],    # Kebun Bambu + Batas Desa (x 9920..14400, y 576)
]

# Lantai gua di bawah Pasar Tuyul sampai Kebun Bambu (x 4608..9920).
const CAVE_SEGMENTS := [
	[72, 78, 26, BOTTOM_ROW],    # x 4608..5056, y 1664 (bawah sumur barat)
	[79, 86, 25, BOTTOM_ROW],    # x 5056..5568, y 1600
	[87, 95, 24, BOTTOM_ROW],    # x 5568..6144, y 1536 (B1)
	[96, 103, 26, BOTTOM_ROW],   # x 6144..6656, y 1664 (katup barat)
	[104, 111, 25, BOTTOM_ROW],  # x 6656..7168, y 1600 (katup timur)
	[112, 120, 27, BOTTOM_ROW],  # x 7168..7744, y 1728 (roda air)
	[121, 128, 25, BOTTOM_ROW],  # x 7744..8256, y 1600 (B2)
	[129, 137, 24, BOTTOM_ROW],  # x 8256..8832, y 1536
	[138, 146, 25, BOTTOM_ROW],  # x 8832..9408, y 1600
	[147, 154, 26, BOTTOM_ROW],  # x 9408..9920, y 1664 (bawah sumur timur)
]

const CAVE_CHECKPOINTS := [5800.0, 8060.0]
# Duri gua: [x pusat, lebar, offset fase].
const CAVE_SPIKES := [
	[5260.0, 64.0, 0.2],
	[6800.0, 64.0, 0.9],
	[8420.0, 64.0, 0.5],
	[9080.0, 64.0, 0.5],
]

# Platform pantul Pogo: [x tengah, y permukaan atas].
const BOUNCE_PLATFORMS := [
	[1536, 500],   # celah Gerbang Desa (tutorial jamur pantul)
	[3008, 620],   # celah Sawah Kabut
	[10920, 440],  # Kebun Bambu: pogo menuju Golden Soul
]
const BOUNCE_SOUL := [10920, 240]

# Papan tutorial: [x, teks, y opsional untuk papan di atas platform / di gua].
const TUTORIALS := [
	[420.0, "Geser: A/D atau panah. Lompat: Spasi."],
	[1400.0, "Jamur pantul: lompat ke atasnya. Tahan Spasi untuk Pogo lebih tinggi!"],
	[1700.0, "Papan kayu: tahan S/Bawah + Spasi untuk turun. Naik ke Loteng Sawah."],
	[2770.0, "Loteng Sawah: nyalakan lentera rendah → tinggi → sedang.", 336.0],
	[2680.0, "Kumpulkan Spirit untuk Ludah Pocong (F/C, 1 Spirit) & Mode Marah (R, 10 Spirit)!"],
	[4440.0, "Turun di sela papan sumur barat untuk menjelajahi Alam Bawah."],
	[5180.0, "Injak musuh untuk isi Sukma. Tahan Shift/X di tanah untuk pulih 1 hati (Sukma 33)."],
	[6200.0, "Roda Air: putar katup barat dulu, lalu katup timur. Ikuti arah pelampung.", 1664.0],
	[9360.0, "Sumur timur: naik lewat papan ke kampung, atau turun ke Alam Bawah."],
	[7740.0, "Bukit Gema: lompati tiga panggung bambu pendek → panjang → pendek.", 320.0],
	[8560.0, "Sentuh Gema Batu di ujung panggung untuk relik Gema Bambu.", 72.0],
	[12160.0, "Waspada: Raja Tuyul menjaga ujung kampung!"],
]

# Teks papan yang sama dalam bahasa gerakan joystick untuk perangkat sentuh.
const TOUCH_TUTORIALS := {
	0: "Geser sisi kiri layar untuk jalan. Tekan tombol LOMPAT di kanan untuk melompat.",
	1: "Jamur pantul: lompat ke atasnya. Tahan tombol LOMPAT untuk Pogo lebih tinggi!",
	2: "Papan kayu: tarik joystick kiri ke bawah untuk turun. Naik ke Loteng Sawah.",
	4: "Kumpulkan Spirit untuk Ludah Pocong (ketuk SKILL) & Mode Marah (tombol Marah)!",
	6: "Injak musuh isi Sukma. Tahan SKILL di tanah saat terluka untuk Pulih! Ketuk di udara = Dash.",
}

# Platform kayu one-way di permukaan: [x tengah, y permukaan atas].
const WOOD_PLATFORMS := [
	# Loteng Sawah: tangga naik dari Gerbang Desa timur
	[1740, 464], [2000, 352], [2260, 240], [2520, 240],
	# Tiga panggung lentera Loteng Sawah (rendah → tinggi → sedang)
	[2840, 336], [3090, 256], [3340, 176], [3600, 256],
	# Turunan Loteng ke Sawah timur / dekat Pasar
	[4320, 460],
	# Papan bantu di tanjakan tebing 64 px (Sawah timur & Bukit Kentongan)
	[3870, 640], [7250, 512], [7640, 384],
	# Alam Bawah: jalur papan atas (bonus)
	[5380, 1472], [5660, 1408], [5960, 1440],
	[6700, 1500], [7300, 1580], [7700, 1580],
	[8400, 1390], [8680, 1430], [8960, 1460], [9240, 1480],
]
# Jembatan Loteng Sawah yang muncul setelah teka-teki lentera selesai.
const LANTERN_BRIDGE := [[3860.0, 256.0], [4120.0, 336.0]]

# Panggung bambu Bukit Gema: [x tengah, y, skala lebar]. Pendek → panjang → pendek.
const BAMBOO_PLATFORMS := [
	[7860, 224, 0.7], [8070, 144, 1.7], [8330, 72, 0.7],
	[8560, 72, 1.6], [8840, 72, 1.6],
	# Turunan ke Kebun Bambu
	[9120, 152, 1.0], [9360, 224, 1.0], [9580, 304, 1.0], [9860, 396, 1.0], [10140, 486, 1.0],
]

# Dekorasi di atas platform kayu: [nama prop, x, y_platform, skala].
const PLATFORM_PROPS := [
	["wooden_crate_01", 1760, 464, 0.36], ["clay_pot_01", 2010, 352, 0.36],
	["oil_lantern_01", 2300, 240, 0.34], ["clay_pot_01", 2560, 240, 0.34],
	["wooden_crate_01", 3880, 256, 0.34], ["oil_lantern_01", 4060, 336, 0.34],
	["oil_lantern_01", 4340, 460, 0.34],
	["oil_lantern_01", 8480, 72, 0.34],
	["oil_lantern_01", 10200, 486, 0.34],
]

# Lentera gantung di bawah papan: [x, y_platform, skala].
const HANGING_LANTERNS := [
	[2000, 352, 0.34], [2520, 240, 0.34], [3090, 256, 0.34], [3600, 256, 0.34],
	[4120, 336, 0.34], [8070, 144, 0.34], [8560, 72, 0.34], [8840, 72, 0.34],
	[9360, 224, 0.34], [10140, 486, 0.34],
]

# Dekorasi: [nama berkas, x, skala, "p"=props | "e"=environments].
const DECOR := [
	# Gerbang Desa
	["gate", 90, 0.5, "e"], ["house_01", 340, 0.5, "e"],
	["bush_01", 720, 0.5, "p"], ["frangipani_tree_01", 900, 0.55, "e"],
	["wooden_fence_01", 1000, 0.55, "p"], ["oil_lantern_01", 1240, 0.5, "p"],
	["wooden_barrel_01", 1330, 0.5, "p"], ["clay_pot_01", 1930, 0.5, "p"],
	["old_well", 2380, 0.5, "e"],
	# Sawah Kabut
	["broken_cart_01", 2800, 0.5, "p"], ["tall_grass_01", 2900, 0.5, "p"],
	["water_jar_01", 3160, 0.5, "p"], ["abandoned_house", 3560, 0.5, "e"],
	["coconut_tree_01", 3840, 0.5, "e"], ["rocks_large_01", 4060, 0.5, "p"],
	["oil_lantern_01", 4540, 0.5, "p"],
	# Pasar Tuyul
	["small_hut", 5240, 0.5, "e"], ["wooden_crate_01", 5420, 0.5, "p"],
	["wooden_barrel_01", 5510, 0.5, "p"], ["house_02", 5920, 0.5, "e"],
	["clay_pot_01", 6080, 0.5, "p"], ["small_hut", 6380, 0.5, "e"],
	["wooden_crate_01", 6640, 0.5, "p"], ["banana_tree_01", 6900, 0.5, "e"],
	["oil_lantern_01", 7120, 0.5, "p"],
	# Bukit Kentongan
	["bamboo_fence_01", 7340, 0.5, "p"], ["wild_flowers_01", 7500, 0.5, "p"],
	["bamboo_fence_01", 7800, 0.5, "p"], ["coconut_tree_01", 8020, 0.5, "e"],
	["tree_stump_01", 8200, 0.5, "p"], ["oil_lantern_01", 8440, 0.5, "p"],
	["house_03", 8760, 0.5, "e"], ["bamboo_fence_01", 9060, 0.5, "p"],
	["wild_flowers_01", 9460, 0.5, "p"],
	# Kebun Bambu
	["bamboo_fence_01", 10000, 0.5, "p"], ["oil_lantern_01", 11180, 0.5, "p"],
	["wild_flowers_01", 11860, 0.5, "p"], ["banana_tree_01", 12060, 0.5, "e"],
	# Batas Desa
	["house_01", 12240, 0.5, "e"], ["frangipani_tree_01", 12520, 0.5, "e"],
	["wooden_fence_01", 12740, 0.5, "p"], ["rocks_large_01", 13320, 0.5, "p"],
	["old_well", 13780, 0.5, "e"], ["house_02", 14040, 0.5, "e"],
]

# Rumpun bambu & tanaman hutan: ["p:nama" | "e:nama", x, skala].
const FOREST_DECOR := [
	["e:bamboo_01", 9480, 0.5], ["e:bamboo_02", 9960, 0.45],
	["e:bamboo_01", 10110, 0.5], ["p:small_flowers", 10260, 0.45],
	["e:bamboo_02", 10480, 0.45], ["p:glowing_mushrooms", 10760, 0.35],
	["p:firefly_cluster", 10990, 0.35], ["e:bamboo_01", 11220, 0.5],
	["e:bamboo_02", 11500, 0.45], ["p:mossy_rocks", 11620, 0.45],
	["e:bamboo_01", 11780, 0.5], ["p:fallen_bamboo", 11920, 0.4],
]

# Spirit energy: [x, y].
const SPIRITS := [
	# Gerbang Desa
	[340, 520], [440, 520], [540, 520], [640, 520],
	[1820, 520], [1960, 520], [2140, 520], [2340, 520],
	# Loteng Sawah: celah, tangga, panggung lentera, jembatan, turunan
	[1470, 440], [1600, 440], [1740, 410], [2000, 300], [2260, 190],
	[2520, 190], [2840, 286], [3090, 206], [3340, 126], [3600, 206],
	[3860, 206], [4120, 286], [4320, 410],
	# Sawah Kabut
	[2560, 648], [2700, 648], [2840, 648],
	[2940, 560], [3070, 560],
	[3160, 648], [3300, 648], [3440, 648], [3580, 648], [3720, 648], [3860, 648],
	[4020, 520], [4160, 520], [4300, 520], [4440, 520],
	# Pasar Tuyul
	[4980, 520], [5150, 520], [5320, 520], [5480, 520], [5760, 520], [5900, 520],
	[6060, 520], [6220, 520], [6380, 520], [6540, 520], [6700, 520], [6860, 520], [7020, 520], [7160, 520],
	# Bukit Kentongan
	[7380, 392], [7540, 392], [7760, 264], [7960, 264], [8100, 264],
	[8240, 392], [8400, 392], [8540, 392],
	[8700, 520], [8860, 520], [9020, 520], [9260, 520], [9440, 520],
	# Bukit Gema: panggung bambu, puncak, turunan ke Kebun
	[7860, 166], [8070, 86], [8330, 14], [8560, 14], [8720, 14], [8840, 14],
	[9120, 94], [9360, 166], [9580, 246], [9860, 338], [10140, 428],
	# Kebun Bambu
	[10060, 520], [10240, 520], [10460, 520], [10720, 520], [11060, 520],
	[11260, 520], [11480, 520], [11640, 520], [11820, 520], [11980, 520],
	# Batas Desa
	[12140, 520], [12300, 520], [12460, 520], [12680, 520], [12860, 520],
	[13000, 520], [13480, 520], [13660, 520], [13860, 520], [14020, 520], [14140, 520],
	# Alam Bawah: lantai gua
	[4720, 1612], [4860, 1612], [5000, 1612],
	[5140, 1548], [5280, 1548], [5440, 1548],
	[5660, 1484], [5940, 1484], [6080, 1484],
	[6240, 1612], [6400, 1612], [6560, 1612],
	[6760, 1548], [6920, 1548], [7080, 1548],
	[7260, 1676], [7400, 1676], [7560, 1676], [7700, 1676],
	[7860, 1548], [7980, 1548], [8180, 1548],
	[8380, 1484], [8520, 1484], [8680, 1484],
	[8880, 1548], [9040, 1548], [9200, 1548], [9340, 1548],
	[9480, 1612], [9600, 1612], [9740, 1612], [9860, 1612],
	# Alam Bawah: jalur papan atas
	[5380, 1412], [5660, 1348], [5960, 1380], [6700, 1440],
	[7300, 1520], [7700, 1520], [8400, 1330], [8680, 1370], [8960, 1400], [9240, 1420],
]
const HEARTS := [[2520, 180], [7920, 250], [10140, 420], [7500, 1640], [11600, 520]]
const SOULS := [[3360, 90], [8460, 1290], [11900, 430], [13680, 420]]

# Semua variasi Tuyul di World 1: [x awal, batas kiri, batas kanan, Tuyul.Variant, y_opsional (-1 = tanah)].
const TUYULS := [
	# Permukaan
	[900, 760, 1100, Tuyul.Variant.PATROL, -1.0],
	[2050, 1850, 2350, Tuyul.Variant.THIEF, -1.0],
	[2750, 2530, 2900, Tuyul.Variant.PATROL, -1.0],
	[3500, 3120, 3860, Tuyul.Variant.STRIKER, -1.0],
	[4250, 3950, 4550, Tuyul.Variant.THIEF, -1.0],
	[5150, 4950, 5350, Tuyul.Variant.PATROL, -1.0],
	[6050, 5750, 6300, Tuyul.Variant.THIEF, -1.0],
	[6750, 6450, 7000, Tuyul.Variant.STRIKER, -1.0],
	[7500, 7320, 7640, Tuyul.Variant.PATROL, -1.0],
	[7900, 7720, 8080, Tuyul.Variant.STRIKER, -1.0],
	[8400, 8160, 8540, Tuyul.Variant.THIEF, -1.0],
	[9030, 8900, 9240, Tuyul.Variant.PATROL, -1.0],
	[10240, 9950, 10450, Tuyul.Variant.THIEF, -1.0],
	[10980, 10680, 11250, Tuyul.Variant.PATROL, -1.0],
	[11700, 11450, 11950, Tuyul.Variant.STRIKER, -1.0],
	[12350, 12050, 12550, Tuyul.Variant.PATROL, -1.0],
	[12850, 12700, 13000, Tuyul.Variant.THIEF, -1.0],
	[13200, 12950, 13540, Tuyul.Variant.RAJA, -1.0],
	# Alam Bawah
	[5150, 5060, 5250, Tuyul.Variant.THIEF, 1600.0],
	[5850, 5700, 6050, Tuyul.Variant.PATROL, 1536.0],
	[6400, 6200, 6600, Tuyul.Variant.STRIKER, 1664.0],
	[7000, 6850, 7150, Tuyul.Variant.PATROL, 1600.0],
	[7900, 7780, 8200, Tuyul.Variant.THIEF, 1600.0],
	[8500, 8300, 8780, Tuyul.Variant.STRIKER, 1536.0],
	[9050, 8850, 9350, Tuyul.Variant.PATROL, 1600.0],
]
# NPC Pedagang Tuyul (ramah) di Pasar Tuyul.
const PEDAGANG_TUYUL_X := 5620.0
# C1..C7 di permukaan (B1, B2 ada di CAVE_CHECKPOINTS).
const CHECKPOINTS := [600.0, 2605.0, 5055.0, 7240.0, 9310.0, 11350.0, 12620.0]

# Duri tanah bersiklus: [x pusat, lebar, offset fase].
const SPIKES := [
	[2150.0, 64.0, 0.0],
	[3650.0, 64.0, 0.6],
	[6200.0, 64.0, 1.2],
	[8800.0, 128.0, 0.4],
	[10600.0, 128.0, 1.0],
	[12380.0, 128.0, 0.3],
]
# Semak berduri statis: [x pusat].
const THORNS := [1150.0, 3240.0, 6520.0, 11680.0, 13640.0]
const PORTAL_X := 14200.0

# --- Cabang 1: Loteng Sawah (teka-teki 3 lentera) ---
# Urutan benar: indeks 0 (rendah) -> 1 (tinggi) -> 2 (sedang).
const LANTERN_POS := [Vector2(2870.0, 336.0), Vector2(3370.0, 176.0), Vector2(3630.0, 256.0)]
const LANTERN_TEX := "res://assets/worlds/world-1-village/props/env_village_oil_lantern_01.png"
const GLOW_TEX := "res://assets/particles/particle_soft_glow.png"
const LANTERN_HINT := "Salah! Lentera padam. Urutan: rendah → tinggi → sedang."

# --- Cabang 2: Alam Bawah / Roda Air (dua katup) ---
const VALVE_POS := [Vector2(6320.0, 1664.0), Vector2(6980.0, 1600.0)]
const WHEEL_POS := Vector2(7480.0, 1728.0)
const VALVE_TEX_DEFAULT := "res://assets/interactables/objects/interact_wooden_switch_default.png"
const VALVE_TEX_ACTIVE := "res://assets/interactables/objects/interact_wooden_switch_activated.png"

# --- Cabang 3: Bukit Gema (relik Gema Bambu) ---
const GEMA_POS := Vector2(8780.0, 72.0)

var _cave_bg: Sprite2D
var _resizable_parallax_sprites: Array[Sprite2D] = []
var _foreground_layers: Array[ParallaxLayer] = []
var _in_cave := false
var _player: Player
var _hud: Hud
var _heal_ring: HealRing
var _finished := false
var _tut_shown := {}
var _pedagang_greeted := false
var _zone := 0
# State teka-teki.
var _lanterns: Array = []
var _lantern_lit: Array = [false, false, false]
var _lantern_progress := 0
var _lantern_done := false
var _valves: Array = []
var _valve_active: Array = [false, false]
var _valve_progress := 0
var _roda_done := false
var _wheel
var _gema_taken := false
var _editor_preview_built := false
var _gema_ring: Sprite2D
var _pulse_time := 0.0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	GameState.reset_run()
	_build_background()
	_build_terrain()
	_build_platforms()
	_build_bounce_platforms()
	_build_tutorials()
	_build_terrain_accents()
	_build_decor()
	_build_cave()
	_build_puzzles()
	_build_pickups()
	_build_hazards()
	_build_enemies()
	_build_npcs()
	_build_checkpoints()
	_build_exit()
	_build_player()
	_heal_ring = HealRing.new()
	add_child(_heal_ring)
	_player.heal_progress_changed.connect(_on_heal_progress_changed)
	_build_ui()
	AudioManager.play_music(MUSIC, -9.0)
	AudioManager.play_ambient(AMBIENT, -18.0)
	_hud.show_message("Kampung Sunyi", 2.5)


func _build_editor_preview() -> void:
	# Hanya membangun lapisan visual agar peta terlihat di viewport 2D editor.
	if not is_inside_tree():
		return
	_editor_preview_built = true
	for child in get_children():
		child.free()
	_foreground_layers.clear()
	_resizable_parallax_sprites.clear()
	_build_background()
	_build_terrain()
	_build_platforms()
	_build_bounce_platforms()
	_build_terrain_accents()
	_build_decor()
	_build_cave()


func _ground_y_at(x: float, segments: Array = GROUND_SEGMENTS) -> float:
	for seg in segments:
		var left := float(seg[0] * TILE)
		var right := float((seg[1] + 1) * TILE)
		if x >= left and x < right:
			return float(seg[2] * TILE)
	return GROUND_TOP


# ------------------------------------------------------------ background ----

func _build_background() -> void:
	var bg := ParallaxBackground.new()
	add_child(bg)
	_add_parallax(bg, "sky", 0.0)
	_add_parallax(bg, "moon", 0.02, 0.4, Vector2(820.0, 50.0))
	_add_parallax(bg, "clouds", 0.05)
	_add_parallax(bg, "mountains", 0.1)
	_add_parallax(bg, "distant_trees", 0.2)
	_add_parallax(bg, "far_houses", 0.3)
	_add_parallax(bg, "rice_fields", 0.45)
	_add_parallax(bg, "midground", 0.6)
	_add_parallax(bg, "fog", 0.75)

	var fg := ParallaxBackground.new()
	fg.layer = 5
	add_child(fg)
	_foreground_layers.append(_add_parallax(fg, "foreground", 1.2))
	_foreground_layers.append(_add_parallax(fg, "foreground_leaves", 1.1))

	_cave_bg = Sprite2D.new()
	_cave_bg.texture = load(BG + "alam_bawah.png")
	_cave_bg.centered = false
	_cave_bg.z_index = -5
	# Tumpangkan langit-langit gua di belakang sawah sebelum bibir sumur.
	_cave_bg.position.y = GROUND_TOP
	var blend := ShaderMaterial.new()
	blend.shader = CAVE_BLEND
	_cave_bg.material = blend
	add_child(_cave_bg)
	if not get_viewport().size_changed.is_connected(_fit_background):
		get_viewport().size_changed.connect(_fit_background)
	_fit_background()


func _fit_background() -> void:
	if not is_inside_tree():
		return
	# Pada mode expand, tinggi viewport bisa melebihi 720 px.
	var viewport_height := get_viewport_rect().size.y
	for sprite in _resizable_parallax_sprites:
		var layer := sprite.get_parent() as ParallaxLayer
		var size := sprite.texture.get_size()
		var factor := viewport_height / size.y
		sprite.scale = Vector2.ONE * factor
		layer.motion_mirroring = Vector2(size.x * factor, 0.0)
	_fit_cave_background()


func _fit_cave_background() -> void:
	var height := KILL_Y + TILE - _cave_bg.position.y
	var size := _cave_bg.texture.get_size()
	var width := maxf(get_viewport_rect().size.x + (CAVE_RIGHT - CAVE_LEFT) * CAVE_SCROLL, height * size.x / size.y)
	_cave_bg.scale = Vector2(width, height) / size


func _add_parallax(parent: ParallaxBackground, bg_name: String, motion_x: float, \
		fixed_scale: float = 0.0, pos: Vector2 = Vector2.ZERO) -> ParallaxLayer:
	var tex := load(BG + bg_name + ".png") as Texture2D
	var layer := ParallaxLayer.new()
	layer.motion_scale = Vector2(motion_x, 0.0)
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.position = pos
	layer.add_child(sprite)
	parent.add_child(layer)
	if fixed_scale > 0.0:
		sprite.scale = Vector2.ONE * fixed_scale
	else:
		_resizable_parallax_sprites.append(sprite)
	return layer


# --------------------------------------------------------------- terrain ----

func _build_terrain() -> void:
	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(TILE, TILE)
	var source := TileSetAtlasSource.new()
	source.texture = load(TERRAIN_TEX)
	source.texture_region_size = Vector2i(TILE, TILE)
	tile_set.add_source(source, 0)
	for cell in GRASS_TILES + SOIL_TILES + [
		Vector2i(0, 0), Vector2i(0, 1), Vector2i(2, 0), Vector2i(2, 1),
		Vector2i(0, 2), Vector2i(1, 2), Vector2i(2, 2),
		Vector2i(3, 0), Vector2i(3, 1), Vector2i(4, 1),
	]:
		if not source.has_tile(cell):
			source.create_tile(cell)

	var layer := TileMapLayer.new()
	layer.tile_set = tile_set
	layer.position.y = -GRASS_OVERHANG
	add_child(layer)

	# Gunakan batas yang sama untuk gambar dan kolisi agar kedua sumur terbuka.
	var occupied := {}
	for seg in GROUND_SEGMENTS + CAVE_SEGMENTS:
		var first: int = seg[0]
		var last: int = seg[1]
		var top_row: int = seg[2]
		var bottom_row: int = seg[3]
		for col in range(first, last + 1):
			for row in range(top_row, bottom_row):
				occupied[Vector2i(col, row)] = true
		var width := (last - first + 1) * TILE
		var depth_px := (bottom_row - top_row) * TILE - GRASS_OVERHANG
		_add_solid(Rect2(first * TILE, top_row * TILE, width, depth_px))

	for pos: Vector2i in occupied.keys():
		var col := pos.x
		var row := pos.y
		var has_up := occupied.has(Vector2i(col, row - 1))
		var has_down := occupied.has(Vector2i(col, row + 1))
		var has_left := occupied.has(Vector2i(col - 1, row))
		var has_right := occupied.has(Vector2i(col + 1, row))
		var has_up_left := occupied.has(Vector2i(col - 1, row - 1))
		var has_up_right := occupied.has(Vector2i(col + 1, row - 1))
		var cell: Vector2i
		if not has_up:
			if not has_left and not has_right:
				cell = Vector2i(3, 0)
			elif not has_left:
				cell = Vector2i(0, 0)
			elif not has_right:
				cell = Vector2i(2, 0)
			else:
				cell = GRASS_TILES[GRASS_PATTERN[col % GRASS_PATTERN.size()]]
		elif not has_down and row < BOTTOM_ROW - 1:
			# Tepi bawah tebing di atas gua. Bulatkan hanya sudut yang terbuka.
			if not has_left:
				cell = Vector2i(0, 2)
			elif not has_right:
				cell = Vector2i(2, 2)
			else:
				cell = Vector2i(1, 2)
		else:
			if not has_left:
				cell = Vector2i(0, 1)
			elif not has_right:
				cell = Vector2i(2, 1)
			elif has_left and not has_up_left:
				cell = Vector2i(3, 1)
			elif has_right and not has_up_right:
				cell = Vector2i(4, 1)
			else:
				var index: int = (col + row * 4) % SOIL_PATTERN.size()
				cell = SOIL_TILES[SOIL_PATTERN[index]]
		layer.set_cell(pos, 0, cell)

	_build_stalactites(occupied)
	_add_solid(Rect2(-60.0, -600.0, 60.0, 2400.0))
	_add_solid(Rect2(LEVEL_WIDTH, -600.0, 60.0, 2400.0))


func _build_stalactites(occupied: Dictionary) -> void:
	# Satukan tepi bawah yang bersambung, lalu putus di setiap mulut sumur.
	var first := -1
	for col in range(ceili(LEVEL_WIDTH / TILE) + 1):
		var cell := Vector2i(col, CAVE_CEILING - 1)
		if occupied.has(cell) and not occupied.has(cell + Vector2i.DOWN):
			if first < 0:
				first = col
		elif first >= 0:
			_add_stalactite_strip(first, col)
			first = -1


func _add_stalactite_strip(first: int, end_col: int) -> void:
	const INSET := 4.0
	const OVERLAP := 16.0
	var span := (end_col - first) * TILE - 2.0 * INSET
	var count := maxi(1, roundi(span / 448.0))
	var width := (span + OVERLAP * (count - 1)) / count
	var top := CAVE_CEILING * TILE - GRASS_OVERHANG - 14.0
	for i in count:
		var rocks := Sprite2D.new()
		rocks.texture = STALACTITES
		rocks.vframes = 3
		rocks.frame = (first + i + 1) % rocks.vframes
		rocks.flip_h = i % 2 == 1
		rocks.centered = false
		rocks.scale.x = width / STALACTITES.get_width()
		rocks.position = Vector2(first * TILE + INSET + i * (width - OVERLAP), top)
		add_child(rocks)


func _add_solid(rect: Rect2) -> void:
	var body := StaticBody2D.new()
	body.collision_layer = 1
	body.collision_mask = 0
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = rect.size
	shape.shape = box
	body.position = rect.position + rect.size * 0.5
	body.add_child(shape)
	add_child(body)


func _add_wood_platform(x: float, y: float, w_scale: float = 1.0, \
		tex_path: String = PLATFORMS + "platform_wooden.png") -> StaticBody2D:
	var tex := load(tex_path) as Texture2D
	var body := StaticBody2D.new()
	body.collision_layer = Player.ONE_WAY_LAYER
	body.collision_mask = 0
	body.position = Vector2(x, y)
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.scale.x = w_scale
	sprite.position = Vector2(-tex.get_width() * 0.5 * w_scale, -2.0)
	body.add_child(sprite)
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2((tex.get_width() - 12.0) * w_scale, 10.0)
	shape.shape = box
	shape.position = Vector2(0.0, 5.0)
	shape.one_way_collision = true
	body.add_child(shape)
	add_child(body)
	return body


func _build_platforms() -> void:
	for p in WOOD_PLATFORMS:
		var w_scale := float(p[2]) if p.size() > 2 else 1.0
		_add_wood_platform(float(p[0]), float(p[1]), w_scale)
	for p in BAMBOO_PLATFORMS:
		_add_wood_platform(float(p[0]), float(p[1]), float(p[2]), PLATFORMS + "platform_bamboo.png")
	# Tiap sumur punya papan zig-zag dari bibir atas sampai lantai gua.
	for x in SHAFTS:
		for step in SHAFT_STEPS:
			var px := float(x) + (60.0 if step % 2 == 0 else -60.0)
			var py := SHAFT_TOP_Y + step * SHAFT_STEP_Y
			_add_wood_platform(px, py)
			if step > 0:
				_add_collectible(Collectible.Kind.SPIRIT, [px, py - 48.0])


func _build_cave() -> void:
	for x in CAVE_CHECKPOINTS:
		var checkpoint := Checkpoint.new()
		checkpoint.position = Vector2(x, _ground_y_at(x, CAVE_SEGMENTS))
		add_child(checkpoint)
	for s in CAVE_SPIKES:
		var spikes := Hazard.new()
		spikes.mode = Hazard.Mode.SPIKES
		spikes.position = Vector2(s[0], _ground_y_at(s[0], CAVE_SEGMENTS))
		spikes.width = s[1]
		spikes.phase_offset = s[2]
		add_child(spikes)
	for x in [5060, 5520, 6200, 6600, 6820, 7200, 7780, 8300, 8700, 9120, 9500, 9760]:
		_place_at(FOREST_PROPS + "glowing_mushrooms.png", x, _ground_y_at(x, CAVE_SEGMENTS), 0.34)
	for x in [4950, 5600, 6300, 7100, 7650, 8000, 8560, 9280, 9700]:
		_place_at(FOREST_PROPS + "mossy_rocks.png", x, _ground_y_at(x, CAVE_SEGMENTS), 0.5)
	for x in [5200, 5900, 6480, 7050, 7850, 8450, 9000, 9560]:
		_place_at(PROPS + "oil_lantern_01.png", x, _ground_y_at(x, CAVE_SEGMENTS), 0.5)
	for x in SHAFTS:
		_place_at(PROPS + "oil_lantern_01.png", float(x + 40), SHAFT_TOP_Y + 2.0, 0.5)
		_place_at(PROPS + "oil_lantern_01.png", float(x - 40), 1456.0, 0.45)


func _update_cave() -> void:
	var pos := _player.global_position
	var over_cave := pos.x >= CAVE_LEFT and pos.x < CAVE_RIGHT
	# Jurang di luar gua tetap memakai batas jatuh kampung.
	_player.kill_y_override = KILL_Y if over_cave else SURFACE_KILL_Y
	var camera := get_viewport().get_camera_2d()
	if camera == null:
		return
	var center := camera.get_screen_center_position()
	# Gerakkan latar lebih pelan dari pemain, tetap menutup layar lebar.
	var width := _cave_bg.texture.get_width() * _cave_bg.scale.x
	var offset_x := (center.x - (CAVE_LEFT + CAVE_RIGHT) * 0.5) * CAVE_SCROLL
	var margin := (width - get_viewport_rect().size.x) * 0.5
	_cave_bg.position.x = center.x - width * 0.5 - clampf(offset_x, -margin, margin)
	var opacity := 1.0 - smoothstep(780.0, 1120.0, center.y)
	for layer in _foreground_layers:
		layer.modulate.a = opacity
	if not _in_cave and pos.y >= 1100.0 and over_cave:
		_in_cave = true
		_hud.show_message("Alam Bawah", 2.0)
	elif _in_cave and pos.y < 840.0:
		_in_cave = false
		_zone = clampi(int(pos.x / ZONE_WIDTH), 0, ZONE_NAMES.size() - 1)
		_hud.show_message("Kampung Sunyi", 1.5)


# -------------------------------------------------------------- puzzles ----

func _build_puzzles() -> void:
	_build_lantern_puzzle()
	_build_water_wheel_puzzle()
	_build_gema_relic()


func _build_lantern_puzzle() -> void:
	var tex := load(LANTERN_TEX) as Texture2D
	var glow_tex := load(GLOW_TEX) as Texture2D
	var sc := 0.42
	for i in LANTERN_POS.size():
		var p: Vector2 = LANTERN_POS[i]
		var sprite := Sprite2D.new()
		sprite.texture = tex
		sprite.centered = false
		sprite.scale = Vector2.ONE * sc
		var used := tex.get_image().get_used_rect()
		var bottom := float(used.position.y + used.size.y)
		var center_x := float(used.position.x) + used.size.x * 0.5
		sprite.position = Vector2(p.x - center_x * sc, p.y + 4.0 - bottom * sc)
		sprite.modulate = Color(0.55, 0.55, 0.72)
		add_child(sprite)
		var glow := Sprite2D.new()
		glow.texture = glow_tex
		glow.position = Vector2(p.x, p.y - 46.0)
		glow.scale = Vector2.ONE * 0.9
		glow.modulate = Color(1.0, 0.72, 0.3, 0.0)
		glow.z_index = 1
		add_child(glow)
		var area := Area2D.new()
		area.collision_layer = 0
		area.collision_mask = 2
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = Vector2(64.0, 120.0)
		shape.shape = box
		shape.position = Vector2(0.0, -60.0)
		area.add_child(shape)
		area.position = Vector2(p.x, p.y)
		add_child(area)
		area.body_entered.connect(_on_lantern_touched.bind(i))
		_lanterns.append({"sprite": sprite, "glow": glow})


func _on_lantern_touched(body: Node2D, index: int) -> void:
	if _lantern_done or not body is Player:
		return
	if _lantern_lit[index]:
		return
	if index == _lantern_progress:
		_lantern_lit[index] = true
		_set_lantern_lit(index, true)
		_lantern_progress += 1
		AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_checkpoint_activate.wav", -8.0)
		if _lantern_progress >= _lanterns.size():
			_solve_lanterns()
	else:
		_reset_lanterns()


func _set_lantern_lit(index: int, lit: bool) -> void:
	var entry: Dictionary = _lanterns[index]
	var sprite: Sprite2D = entry["sprite"]
	var glow: Sprite2D = entry["glow"]
	sprite.modulate = Color.WHITE if lit else Color(0.55, 0.55, 0.72)
	glow.modulate.a = 0.8 if lit else 0.0


func _reset_lanterns() -> void:
	for i in _lantern_lit.size():
		_lantern_lit[i] = false
		_set_lantern_lit(i, false)
	_lantern_progress = 0
	if is_instance_valid(_hud):
		_hud.show_message(LANTERN_HINT, 2.5)


func _solve_lanterns() -> void:
	_lantern_done = true
	# Dipanggil dari body_entered: tambah node ditunda agar fisika tidak berubah saat flush.
	_open_lantern_bridge.call_deferred()
	if is_instance_valid(_hud):
		_hud.show_message("Loteng terbuka! Lentera Kecil + pintasan ke Pasar didapat.", 3.0)


func _open_lantern_bridge() -> void:
	for p in LANTERN_BRIDGE:
		_add_wood_platform(p[0], p[1])
	_add_collectible(Collectible.Kind.SOUL, [3990, 170])
	_add_collectible(Collectible.Kind.HEART, [4260, 300])
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_portal_open.wav", -8.0)
	VfxOnce.spawn(self, "res://assets/effects/vfx_collect_sparkle", Vector2(2870, 290), 1.0, 24.0)


func _build_water_wheel_puzzle() -> void:
	var default_tex := load(VALVE_TEX_DEFAULT) as Texture2D
	var glow_tex := load(GLOW_TEX) as Texture2D
	var sc := 0.8
	for i in VALVE_POS.size():
		var p: Vector2 = VALVE_POS[i]
		var sprite := Sprite2D.new()
		sprite.texture = default_tex
		sprite.centered = false
		sprite.scale = Vector2.ONE * sc
		var used := default_tex.get_image().get_used_rect()
		var bottom := float(used.position.y + used.size.y)
		var center_x := float(used.position.x) + used.size.x * 0.5
		sprite.position = Vector2(p.x - center_x * sc, p.y + 4.0 - bottom * sc)
		add_child(sprite)
		var glow := Sprite2D.new()
		glow.texture = glow_tex
		glow.position = Vector2(p.x, p.y - 40.0)
		glow.scale = Vector2.ONE * 0.8
		glow.modulate = Color(0.45, 0.8, 1.0, 0.0)
		glow.z_index = 1
		add_child(glow)
		var area := Area2D.new()
		area.collision_layer = 0
		area.collision_mask = 2
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = Vector2(88.0, 120.0)
		shape.shape = box
		shape.position = Vector2(0.0, -60.0)
		area.add_child(shape)
		area.position = Vector2(p.x, p.y)
		add_child(area)
		area.body_entered.connect(_on_valve_touched.bind(i))
		_valves.append({"sprite": sprite, "glow": glow})
	_wheel = WaterWheel.new()
	_wheel.position = WHEEL_POS + Vector2(0.0, -84.0)
	_wheel.z_index = 0
	add_child(_wheel)


func _on_valve_touched(body: Node2D, index: int) -> void:
	if _roda_done or not body is Player:
		return
	if _valve_active[index]:
		return
	if index == _valve_progress:
		_valve_active[index] = true
		_set_valve_active(index, true)
		_valve_progress += 1
		AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_checkpoint_activate.wav", -8.0)
		if _valve_progress >= _valves.size():
			_solve_roda()
	else:
		_reset_valves()


func _set_valve_active(index: int, active: bool) -> void:
	var entry: Dictionary = _valves[index]
	var sprite: Sprite2D = entry["sprite"]
	var glow: Sprite2D = entry["glow"]
	sprite.texture = load(VALVE_TEX_ACTIVE if active else VALVE_TEX_DEFAULT) as Texture2D
	glow.modulate.a = 0.75 if active else 0.0


func _reset_valves() -> void:
	for i in _valve_active.size():
		_valve_active[i] = false
		_set_valve_active(i, false)
	_valve_progress = 0
	if is_instance_valid(_hud):
		_hud.show_message("Air meluap! Ikuti arah pelampung: katup barat dulu.", 2.5)


func _solve_roda() -> void:
	_roda_done = true
	if _wheel != null:
		_wheel.spinning = true
	_spawn_roda_rewards.call_deferred()
	if is_instance_valid(_hud):
		_hud.show_message("Roda air berputar! Diskon pedagang + jalur pintas dua arah.", 3.2)


func _spawn_roda_rewards() -> void:
	_add_collectible(Collectible.Kind.SOUL, [7600, 1620])
	_add_collectible(Collectible.Kind.HEART, [7340, 1650])
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_portal_open.wav", -8.0)
	VfxOnce.spawn(self, "res://assets/effects/vfx_collect_sparkle", WHEEL_POS + Vector2(0.0, -130.0), 1.2, 24.0)


func _build_gema_relic() -> void:
	_place_at(FOREST_ENVS + "shrine.png", GEMA_POS.x, GEMA_POS.y, 0.30)
	_gema_ring = Sprite2D.new()
	_gema_ring.texture = load(GLOW_TEX) as Texture2D
	_gema_ring.position = GEMA_POS + Vector2(0.0, -96.0)
	_gema_ring.modulate = Color(0.72, 0.58, 1.0, 0.5)
	_gema_ring.z_index = -1
	add_child(_gema_ring)
	var area := Area2D.new()
	area.collision_layer = 0
	area.collision_mask = 2
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2(160.0, 220.0)
	shape.shape = box
	shape.position = Vector2(0.0, -100.0)
	area.add_child(shape)
	area.position = GEMA_POS
	add_child(area)
	area.body_entered.connect(_on_gema_touched)


func _on_gema_touched(body: Node2D) -> void:
	if _gema_taken or not body is Player:
		return
	_gema_taken = true
	_spawn_gema_rewards.call_deferred()
	if is_instance_valid(_hud):
		_hud.show_message("Relik Gema Bambu didapat! Gema menggema sampai ke Kebun Bambu.", 3.2)


func _spawn_gema_rewards() -> void:
	_add_collectible(Collectible.Kind.SOUL, [8780, 10])
	_add_collectible(Collectible.Kind.HEART, [8640, 20])
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_checkpoint_activate.wav", -4.0)
	VfxOnce.spawn(self, "res://assets/effects/vfx_collect_sparkle", GEMA_POS + Vector2(0.0, -120.0), 1.2, 24.0)


func _update_pulse(delta: float) -> void:
	_pulse_time += delta
	if _gema_ring != null:
		var pulse := 0.5 + 0.5 * sin(_pulse_time * 3.0)
		_gema_ring.scale = Vector2.ONE * (1.4 + 0.5 * pulse)
		_gema_ring.modulate.a = 0.35 + 0.3 * pulse


# ------------------------------------------------------------ tutorial ----

func _build_bounce_platforms() -> void:
	for p in BOUNCE_PLATFORMS:
		var b := BouncePlatform.new()
		b.position = Vector2(p[0], p[1])
		add_child(b)


func _build_tutorials() -> void:
	for i in TUTORIALS.size():
		var t: Array = TUTORIALS[i]
		var y := float(t[2]) if t.size() > 2 else _ground_y_at(t[0])
		_place_at(PROPS + "sign_01.png", t[0], y, 0.5)


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if not _editor_preview_built and is_inside_tree():
			_build_editor_preview()
		return
	if _player == null or not is_instance_valid(_player):
		return
	_update_cave()
	_update_zone()
	_update_pulse(delta)
	if is_instance_valid(_heal_ring):
		_heal_ring.global_position = _player.global_position + Vector2(0.0, -20.0)
	for i in TUTORIALS.size():
		if _tut_shown.has(i):
			continue
		var t: Array = TUTORIALS[i]
		var tx := float(t[0])
		var ty := float(t[2]) if t.size() > 2 else _ground_y_at(tx)
		if absf(_player.global_position.x - tx) < 90.0 and absf(_player.global_position.y - ty) < 140.0:
			_tut_shown[i] = true
			var tutorial_text := str(t[1])
			if TouchControls.is_touch_layout_active():
				tutorial_text = str(TOUCH_TUTORIALS.get(i, tutorial_text))
			_hud.show_message(tutorial_text, 3.5)
	if not _pedagang_greeted:
		var py := _ground_y_at(PEDAGANG_TUYUL_X)
		if absf(_player.global_position.x - PEDAGANG_TUYUL_X) < 95.0 and absf(_player.global_position.y - py) < 120.0:
			_pedagang_greeted = true
			if _roda_done:
				_hud.show_message("Pedagang Tuyul: Roda airmu berputar! Ini diskon untukmu, hati-hati dengan Raja Tuyul!", 4.0)
			else:
				_hud.show_message("Pedagang Tuyul: Hati-hati! Raja Tuyul & pasukannya menjaga ujung kampung.", 4.0)


func _update_zone() -> void:
	if _in_cave:
		return
	var pos := _player.global_position
	if pos.y > 1000.0:
		return
	var z := clampi(int(pos.x / ZONE_WIDTH), 0, ZONE_NAMES.size() - 1)
	if z == _zone:
		return
	_zone = z
	_hud.show_message(ZONE_NAMES[z], 1.8)


func _on_heal_progress_changed(progress: float) -> void:
	if is_instance_valid(_heal_ring):
		_heal_ring.progress = progress


# ----------------------------------------------------------------- decor ----

func _build_terrain_accents() -> void:
	# Batu & rumput di setiap sudut kaki tebing (pertemuan teras rendah & tebing tinggi)
	# serta aksen rumput/batu kecil sepanjang permukaan tanah agar lebih rapi & alami.
	var rng := RandomNumberGenerator.new()
	rng.seed = 101
	for i in GROUND_SEGMENTS.size() - 1:
		var a: Array = GROUND_SEGMENTS[i]
		var b: Array = GROUND_SEGMENTS[i + 1]
		if a[1] + 1 != b[0] or a[2] == b[2]:
			continue
		var seam_x := float(b[0] * TILE)
		if a[2] > b[2]:
			# Teras kiri lebih rendah bertemu dinding kanan
			_place_on_ground(PROPS + "rocks_01.png", seam_x - 30.0, 0.50)
			_place_on_ground(PROPS + "tall_grass_01.png", seam_x - 52.0, 0.45)
		else:
			# Dinding kiri bertemu teras kanan lebih rendah
			_place_on_ground(PROPS + "rocks_01.png", seam_x + 30.0, 0.50)
			_place_on_ground(PROPS + "tall_grass_01.png", seam_x + 52.0, 0.45)

	var accents := [
		["small_grass_01", 0.48],
		["rocks_01", 0.42],
		["fallen_leaves_01", 0.46],
		["tall_grass_01", 0.44],
	]
	for seg in GROUND_SEGMENTS:
		var left := float(seg[0] * TILE) + 72.0
		var right := float((seg[1] + 1) * TILE) - 72.0
		var x := left + rng.randf_range(20.0, 90.0)
		while x < right:
			if _is_clear_for_accent(x):
				var pick: Array = accents[rng.randi() % accents.size()]
				_place_on_ground(PROPS + pick[0] + ".png", x, float(pick[1]) * rng.randf_range(0.88, 1.12))
			x += rng.randf_range(190.0, 290.0)


func _is_clear_for_accent(x: float) -> bool:
	if absf(x - PORTAL_X) < 110.0 or absf(x - PEDAGANG_TUYUL_X) < 70.0:
		return false
	for cp in CHECKPOINTS:
		if absf(x - float(cp)) < 64.0:
			return false
	for sp in SPIKES:
		if absf(x - float(sp[0])) < float(sp[1]) * 0.5 + 36.0:
			return false
	for th in THORNS:
		if absf(x - float(th)) < 84.0:
			return false
	return true


func _build_decor() -> void:
	for d in DECOR:
		if d[3] == "x":
			continue
		var path: String = (PROPS if d[3] == "p" else ENVS) + d[0] + ".png"
		_place_on_ground(path, d[1], d[2])
	for d in FOREST_DECOR:
		var tag: String = str(d[0])
		var base: String = FOREST_PROPS if tag.begins_with("p:") else FOREST_ENVS
		_place_on_ground(base + tag.substr(2) + ".png", d[1], d[2])
	for p in PLATFORM_PROPS:
		_place_at(PROPS + p[0] + ".png", float(p[1]), float(p[2]), float(p[3]))
	var lantern_tex := load(PROPS + "hanging_lantern_01.png") as Texture2D
	if lantern_tex != null:
		for l in HANGING_LANTERNS:
			var sprite := Sprite2D.new()
			sprite.texture = lantern_tex
			sprite.centered = false
			var sc := float(l[2])
			sprite.scale = Vector2.ONE * sc
			sprite.position = Vector2(float(l[0]) - lantern_tex.get_width() * 0.5 * sc, float(l[1]) + 18.0)
			sprite.z_index = -1
			add_child(sprite)


func _place_on_ground(path: String, x: float, sprite_scale: float) -> void:
	_place_at(path, x, _ground_y_at(x), sprite_scale)


func _place_at(path: String, x: float, surface_y: float, sprite_scale: float) -> void:
	if not ResourceLoader.exists(path):
		push_warning("Dekorasi tidak ditemukan: %s" % path)
		return
	var tex := load(path) as Texture2D
	var used := tex.get_image().get_used_rect()
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.scale = Vector2.ONE * sprite_scale
	var bottom := float(used.position.y + used.size.y)
	var center_x := float(used.position.x) + used.size.x * 0.5
	sprite.position = Vector2(x - center_x * sprite_scale, surface_y + 4.0 - bottom * sprite_scale)
	sprite.z_index = -1
	add_child(sprite)


# ------------------------------------------------------------- gameplay ----

func _build_pickups() -> void:
	for p in SPIRITS:
		_add_collectible(Collectible.Kind.SPIRIT, p)
	_add_collectible(Collectible.Kind.SOUL, BOUNCE_SOUL)
	for p in HEARTS:
		_add_collectible(Collectible.Kind.HEART, p)
	for p in SOULS:
		_add_collectible(Collectible.Kind.SOUL, p)


func _add_collectible(kind: Collectible.Kind, p: Array) -> void:
	var c := Collectible.new()
	c.kind = kind
	c.position = Vector2(p[0], p[1])
	add_child(c)


func _build_enemies() -> void:
	for t in TUYULS:
		var e := Tuyul.new()
		e.variant = t[3]
		e.pit_despawn_y = KILL_Y
		var spawn_y: float = float(t[4]) if t[4] > 0.0 else _ground_y_at(t[0])
		e.position = Vector2(t[0], spawn_y)
		e.patrol_min_x = t[1]
		e.patrol_max_x = t[2]
		add_child(e)


func _build_npcs() -> void:
	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"idle", "res://assets/characters/npcs/pedagang_tuyul/npc_pedagang_tuyul_idle", 7.0, true)
	var npc := AnimatedSprite2D.new()
	npc.sprite_frames = frames
	var sc := 0.34
	npc.scale = Vector2.ONE * sc
	npc.position = Vector2(PEDAGANG_TUYUL_X, _ground_y_at(PEDAGANG_TUYUL_X) - (236.0 - 128.0) * sc)
	npc.z_index = -1
	add_child(npc)
	npc.play(&"idle")


func _build_checkpoints() -> void:
	for x in CHECKPOINTS:
		var c := Checkpoint.new()
		c.position = Vector2(x, _ground_y_at(x))
		add_child(c)


func _build_hazards() -> void:
	for s in SPIKES:
		var h := Hazard.new()
		h.mode = Hazard.Mode.SPIKES
		h.position = Vector2(s[0], _ground_y_at(s[0]))
		h.width = s[1]
		h.phase_offset = s[2]
		add_child(h)
	for x in THORNS:
		var h := Hazard.new()
		h.mode = Hazard.Mode.THORN_BUSH
		h.position = Vector2(x, _ground_y_at(x))
		h.width = 128.0
		add_child(h)


func _build_exit() -> void:
	var portal := ExitPortal.new()
	portal.position = Vector2(PORTAL_X, _ground_y_at(PORTAL_X))
	portal.reached.connect(_on_exit_reached)
	add_child(portal)


func _build_player() -> void:
	_player = Player.new()
	_player.position = SPAWN
	_player.kill_y_override = SURFACE_KILL_Y
	add_child(_player)

	var camera := Camera2D.new()
	camera.limit_left = 0
	camera.limit_right = int(LEVEL_WIDTH)
	camera.limit_top = int(LEVEL_TOP)
	camera.limit_bottom = int(LEVEL_BOTTOM)
	camera.position_smoothing_enabled = true
	camera.position_smoothing_speed = 8.0
	camera.position = Vector2(0.0, -30.0)
	_player.add_child(camera)


func _build_ui() -> void:
	_hud = Hud.new()
	add_child(_hud)
	_player.rage_seconds_changed.connect(_hud.show_rage_seconds)
	add_child(TouchControls.new())
	GameState.checkpoint_reached.connect(_on_checkpoint_reached)


func _on_checkpoint_reached(_pos: Vector2) -> void:
	if is_instance_valid(_hud):
		_hud.show_message("Checkpoint!", 1.0)


func _on_exit_reached() -> void:
	if _finished:
		return
	_finished = true
	_player.set_physics_process(false)
	_player.velocity = Vector2.ZERO
	_player.visible = false
	AudioManager.play_sfx("res://assets/audio/sfx/player/sfx_poci_victory.wav", -3.0)
	_hud.show_message("Kampung Sunyi selesai! Skor %d — lanjut ke Hutan Bambu..." % GameState.score, 2.0)
	await get_tree().create_timer(2.2).timeout
	if is_inside_tree():
		get_tree().change_scene_to_file("res://scenes/world2.tscn")


# Roda air di Alam Bawah. Menggambar sendiri agar tidak butuh aset baru.
class WaterWheel extends Node2D:
	const R := 68.0
	const WOOD := Color(0.45, 0.29, 0.16)
	const WOOD_LIGHT := Color(0.62, 0.42, 0.24)
	const WATER := Color(0.42, 0.72, 0.95, 0.9)
	var spinning := false
	var _angle := 0.0
	var _speed := 0.0

	func _process(delta: float) -> void:
		_speed = move_toward(_speed, 3.2 if spinning else 0.0, delta * 2.5)
		if _speed > 0.0:
			_angle += _speed * delta
			queue_redraw()

	func _draw() -> void:
		# Tiang penyangga & air di dasar roda.
		draw_rect(Rect2(-60.0, 0.0, 14.0, 96.0), WOOD)
		draw_rect(Rect2(46.0, 0.0, 14.0, 96.0), WOOD)
		draw_line(Vector2(-60.0, 74.0), Vector2(-34.0, 0.0), WOOD_LIGHT, 8.0)
		draw_line(Vector2(60.0, 74.0), Vector2(34.0, 0.0), WOOD_LIGHT, 8.0)
		if spinning:
			draw_arc(Vector2(0.0, 68.0), 76.0, PI * 0.15, PI * 0.85, 18, WATER, 5.0, true)
		# Roda: lingkar luar, lingkar dalam, delapan jari-jari & bilah.
		draw_arc(Vector2.ZERO, R, 0.0, TAU, 32, WOOD_LIGHT, 9.0, true)
		draw_arc(Vector2.ZERO, R - 12.0, 0.0, TAU, 32, WOOD, 4.0, true)
		for i in 8:
			var a := _angle + TAU * float(i) / 8.0
			var dir := Vector2(cos(a), sin(a))
			var perp := Vector2(-dir.y, dir.x)
			draw_line(dir * 10.0, dir * R, WOOD_LIGHT, 5.0, true)
			draw_line(dir * R + perp * 10.0, dir * R - perp * 10.0, WOOD, 6.0, true)
		draw_circle(Vector2.ZERO, 12.0, WOOD_LIGHT)
		draw_circle(Vector2.ZERO, 5.0, WOOD)
