extends Node2D
## World 1 - Kampung Sunyi dan Alam Bawah.
## Dua sumur menghubungkan kampung dengan gua di bawahnya tanpa pindah scene.
## Platform kayu bersifat one-way dan bisa ditembus ke bawah dengan S/Bawah + Spasi.

const TILE := 64
const GROUND_TOP := 576.0
const LEVEL_WIDTH := 9600.0
const LEVEL_TOP := -220.0
const LEVEL_BOTTOM := 2432.0
const BOTTOM_ROW := 42
const KILL_Y := 2600.0
const SURFACE_KILL_Y := 1320.0
const CAVE_CEILING := 17
const CAVE_LEFT := 28 * TILE
const CAVE_RIGHT := 114 * TILE
const SHAFTS := [2848, 6432]
const CAVE_SCROLL := 0.35
const CAVE_BLEND := preload("res://resources/village_cave_blend.gdshader")

const BG := "res://assets/worlds/world-1-village/backgrounds/bg_village_"
const PROPS := "res://assets/worlds/world-1-village/props/env_village_"
const ENVS := "res://assets/worlds/world-1-village/environments/env_village_"
const FOREST_PROPS := "res://assets/worlds/world-2-bamboo_forest/props/env_forest_"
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

# [kolom awal, kolom akhir inklusif, baris permukaan, batas bawah eksklusif].
# Kolom 42–46 dan 98–102 dibiarkan terbuka untuk dua sumur.
const GROUND_SEGMENTS := [
	[0, 23, 9, BOTTOM_ROW], [26, 27, 9, BOTTOM_ROW],
	[28, 33, 9, CAVE_CEILING], [34, 41, 13, CAVE_CEILING],
	[47, 56, 9, CAVE_CEILING], [57, 67, 7, CAVE_CEILING],
	[68, 79, 5, CAVE_CEILING], [80, 97, 13, CAVE_CEILING],
	[103, 113, 9, CAVE_CEILING], [114, 124, 9, BOTTOM_ROW],
	[127, 149, 7, BOTTOM_ROW],
]

# Teras timur dan barat mengapit jurang di bawah jembatan tengah.
const CAVE_SEGMENTS := [
	[28, 32, 24, BOTTOM_ROW], [33, 35, 25, BOTTOM_ROW],
	[36, 49, 26, BOTTOM_ROW], [50, 55, 27, BOTTOM_ROW],
	[56, 61, 29, BOTTOM_ROW], [62, 67, 30, BOTTOM_ROW],
	[68, 72, 32, BOTTOM_ROW], [76, 81, 31, BOTTOM_ROW],
	[82, 89, 30, BOTTOM_ROW], [90, 93, 28, BOTTOM_ROW],
	[94, 96, 27, BOTTOM_ROW], [97, 104, 26, BOTTOM_ROW],
	[105, 108, 25, BOTTOM_ROW], [109, 113, 24, BOTTOM_ROW],
]

# Platform pantul Pogo: [x tengah, y permukaan atas].
const BOUNCE_PLATFORMS := [
	[1560, 480], [1840, 350], [2100, 230], # Pogo naik ke jalur atap tinggi Zona 2
	[5820, 756],                           # Pogo dari lembah Zona 4 ke tingkat tengah
	[6140, 756],                           # Pogo bantu naik di sisi timur Zona 4
	[8064, 520],                           # Pogo lintas jurang ke dataran tinggi akhir
	[3500, 1664], [4500, 1984], [5570, 1856],
]
const BOUNCE_SOUL := [2100, 110] # Golden Soul di puncak pogo Zona 2

# Papan tutorial: [x, teks, y opsional untuk papan di atas platform].
const TUTORIALS := [
	[420.0, "Geser: A/D atau panah. Lompat: Spasi."],
	[840.0, "Tahan S/Bawah + Spasi di platform kayu untuk turun ke bawah."],
	[1420.0, "Jamur pantul: lompat ke atasnya. Tahan Spasi untuk Pogo lebih tinggi!"],
	[1920.0, "Injak Tuyul untuk isi Sukma. Tekan F/C untuk Ludah Pocong (1 Sukma per ludah)!"],
	[2740.0, "Turun di sela papan untuk menjelajahi Alam Bawah.", 576.0],
	[3160.0, "Tahan Shift/X di tanah untuk pulih 1 hati (Sukma 33). Ketuk cepat = dash."],
	[6200.0, "Sumur timur menuju Alam Bawah. Ikuti lentera di bawah.", 410.0],
	[2790.0, "Lompat dua kali dari papan ke papan untuk naik ke kampung.", 1664.0],
	[6400.0, "Lompat dua kali dari papan ke papan untuk naik ke kampung.", 1664.0],
]

# Platform kayu one-way (bisa dinaiki dari bawah & ditembus turun dengan S/Bawah + Spasi).
const WOOD_PLATFORMS := [
	# Zona 1: tangga kayu ke atap & bonus atas
	[980, 504], [1220, 424], [1000, 344],
	# Zona 2: jembatan atas di atas lembah bawah (drop-through ke y=832!) + tingkat tengah + tangga naik
	[2290, 576], [2540, 576], [2800, 576],
	[2320, 210], [2620, 240], [2460, 395],
	[2440, 710], [2720, 736], [2900, 646],
	# Zona 3: tangga menanjak ke bukit (y=576 -> 448 -> 320) & cabang atas puncak
	[3550, 504],
	[4260, 376],
	[4560, 240], [4820, 160],
	# Zona 4: poros turun (y=320 -> 832), rute langit atas, tingkat tengah (isi ruang!), & tangga naik
	[5240, 440], [5240, 580], [5240, 710],
	[5420, 320], [5700, 260], [5980, 320], [6240, 410], [6480, 500],
	[5500, 560], [5780, 510], [6060, 570], [6340, 640],
	[6360, 740], [6500, 650], [6360, 570],
	# Zona 5: rute atas & tangga aman menuju dataran akhir (y=448)
	[7060, 490], [7320, 400], [7580, 310], [7920, 496],
	[8560, 368], [8840, 288],
	# Alam Bawah: ceruk barat, jalur atas, jembatan jurang, ceruk timur.
	[2190, 1472], [1990, 1360], [2420, 1552], [2610, 1440],
	[3200, 1552], [3430, 1440], [3670, 1350], [3920, 1420],
	[4140, 1510], [4370, 1430], [4610, 1340], [4850, 1430],
	[5090, 1520], [5330, 1420], [5560, 1510], [5790, 1610],
	[6010, 1500], [6160, 1390],
	[3690, 1760], [3890, 1640], [4200, 1808], [4430, 1696],
	[4650, 1800], [4768, 1952], [4960, 1840], [5160, 1730],
	[5390, 1810], [5680, 1728], [5920, 1664],
	[6680, 1552], [6890, 1440], [7120, 1330],
]

# Dekorasi di atas platform kayu: [nama prop, x, y_platform, skala].
const PLATFORM_PROPS := [
	["oil_lantern_01", 930, 504, 0.42],
	["wooden_crate_01", 2245, 576, 0.42],
	["clay_pot_01", 2855, 576, 0.42],
	["oil_lantern_01", 5370, 320, 0.42],
	["wooden_crate_01", 5745, 260, 0.40],
	["small_grass_01", 5450, 560, 0.44],
	["oil_lantern_01", 5825, 510, 0.42],
	["clay_pot_01", 6015, 570, 0.42],
	["wild_flowers_01", 6285, 410, 0.40],
	["oil_lantern_01", 7365, 400, 0.42],
]

# Lentera gantung di bawah jembatan kayu (mengisi ruang udara & memberi kedalaman): [x, y_platform, skala].
const HANGING_LANTERNS := [
	[1220, 424, 0.36],
	[2540, 576, 0.38],
	[2460, 395, 0.34],
	[4560, 240, 0.36],
	[5420, 320, 0.40],
	[5700, 260, 0.38],
	[5980, 320, 0.40],
	[5500, 560, 0.38],
	[5780, 510, 0.38],
	[6060, 570, 0.38],
	[6240, 410, 0.36],
	[7320, 400, 0.36],
	[8840, 288, 0.36],
	[2190, 1472, 0.40], [3430, 1440, 0.45], [3920, 1420, 0.38],
	[4370, 1430, 0.44], [4850, 1430, 0.44], [5330, 1420, 0.38],
	[6010, 1500, 0.45], [6890, 1440, 0.40],
]

# Dekorasi: [nama berkas, x, skala, "p"=props | "e"=environments].
const DECOR := [
	["gate", 140, 0.5, "e"],
	["house_01", 560, 0.55, "e"], ["frangipani_tree_01", 880, 0.6, "e"],
	["bush_01", 320, 0.6, "p"], ["wooden_fence_01", 700, 0.6, "p"],
	["oil_lantern_01", 1060, 0.6, "p"], ["wooden_barrel_01", 1300, 0.6, "p"],
	["old_well", 1840, 0.55, "e"], ["clay_pot_01", 2040, 0.6, "p"],
	# Lembah bawah Zona 2 (y=832)
	["rocks_large_01", 2320, 0.6, "p"], ["tall_grass_01", 2480, 0.6, "p"],
	["broken_cart_01", 2600, 0.5, "p"],
	# Zona 3 (y=576 -> 448 -> 320)
	["coconut_tree_01", 3280, 0.6, "e"], ["wooden_crate_01", 3460, 0.6, "p"],
	["abandoned_house", 3900, 0.55, "e"], ["water_jar_01", 4120, 0.6, "p"],
	["house_02", 4640, 0.55, "e"], ["bush_large_01", 4940, 0.6, "p"],
	# Lembah dalam Zona 4 (y=896)
	["rocks_large_01", 5480, 0.6, "p"], ["tree_stump_01", 5760, 0.6, "p"],
	["wild_flowers_01", 5990, 0.6, "p"], ["oil_lantern_01", 6220, 0.6, "p"],
	# Zona 5 (y=576 -> 448)
	["banana_tree_01", 6880, 0.6, "e"], ["bamboo_fence_01", 7180, 0.6, "p"],
	["house_03", 7560, 0.55, "e"], ["bush_01", 7780, 0.6, "p"],
	["frangipani_tree_01", 8400, 0.6, "e"], ["house_01", 8940, 0.55, "e"],
	["wild_flowers_01", 9140, 0.6, "p"],
]

# Spirit energy: [x, y].
const SPIRITS := [
	# Zona 1
	[360, 520], [460, 520], [560, 520], [660, 520],
	[980, 444], [1220, 364], [1000, 284],
	# Zona 2 (atas & lembah bawah y=832)
	[1760, 520], [2320, 150], [2620, 180],
	[2320, 776], [2440, 776], [2560, 776], [2680, 776], [2720, 676], [2900, 586],
	# Zona 3 (bukit naik)
	[3300, 520], [3550, 444], [3800, 392], [4020, 392],
	[4560, 180], [4820, 100],
	# Zona 4 (rute langit, tingkat tengah, & lembah dalam y=832)
	[5420, 260], [5700, 200], [5980, 260], [6240, 350],
	[5500, 500], [5780, 450], [6060, 510],
	[5460, 776], [5580, 776], [5700, 776], [5820, 776], [5940, 776],
	[6360, 680], [6500, 590],
	# Zona 5
	[6900, 520], [7060, 430], [7320, 340], [7580, 250],
	[8300, 392], [8560, 308], [8840, 228], [9060, 392], [9180, 392],
	# Alam Bawah: jalur lentera di atas dan penyeberangan di dasar gua.
	[2190, 1412], [2420, 1492], [2610, 1380],
	[3200, 1492], [3430, 1380], [3670, 1290], [3920, 1360],
	[4140, 1450], [4370, 1370], [4850, 1370], [5090, 1460],
	[5330, 1360], [5560, 1450], [5790, 1550], [6010, 1440], [6160, 1330],
	[3320, 1672], [3690, 1700], [3890, 1580], [4200, 1748],
	[4430, 1636], [4650, 1740], [4768, 1892], [4960, 1780],
	[5160, 1670], [5390, 1750], [5680, 1668], [5920, 1604],
	[6680, 1492], [6890, 1380],
]
const HEARTS := [[2908, 776], [5900, 776], [7580, 210], [2340, 1608], [5200, 1928], [6930, 1544]]
const SOULS := [[4820, 70], [5700, 160], [8840, 195], [1990, 1290], [4610, 1270], [7120, 1260]]

# Semua variasi Tuyul di World 1: [x awal, batas kiri, batas kanan, Tuyul.Variant, y_opsional (-1 = tanah)].
# - PATROL  : patroli & kejar    - THIEF : lincah pencuri Spirit
# - STRIKER : serangan menerjang - RAJA  : Boss Raja Tuyul di dataran akhir
const TUYULS := [
	[700, 500, 920, Tuyul.Variant.PATROL, -1.0],
	[2600, 2490, 2650, Tuyul.Variant.THIEF, -1.0],
	[3860, 3720, 4010, Tuyul.Variant.STRIKER, -1.0],
	[4720, 4440, 4980, Tuyul.Variant.THIEF, -1.0],
	[5780, 5710, 5850, Tuyul.Variant.PATROL, 510.0], # Tuyul jaga tingkat tengah Zona 4!
	[5920, 5740, 6030, Tuyul.Variant.STRIKER, -1.0],
	[7160, 7040, 7320, Tuyul.Variant.PATROL, -1.0],
	[8760, 8340, 9120, Tuyul.Variant.RAJA, -1.0],
	[1990, 1870, 2070, Tuyul.Variant.THIEF, 1536.0],
	[3350, 3240, 3400, Tuyul.Variant.PATROL, 1728.0],
	[3920, 3850, 3990, Tuyul.Variant.THIEF, 1420.0],
	[4130, 4010, 4180, Tuyul.Variant.STRIKER, 1920.0],
	[5000, 4900, 5050, Tuyul.Variant.PATROL, 1984.0],
	[5330, 5260, 5400, Tuyul.Variant.PATROL, 1420.0],
	[5400, 5300, 5470, Tuyul.Variant.STRIKER, 1920.0],
	[7150, 7000, 7240, Tuyul.Variant.THIEF, 1536.0],
]
# NPC Pedagang Tuyul (ramah) di pelataran tengah.
const PEDAGANG_TUYUL_X := 3220.0
const CHECKPOINTS := [1360.0, 3100.0, 5340.0, 6720.0, 8240.0]

# Duri tanah bersiklus: [x pusat, lebar, offset fase].
const SPIKES := [
	[1268.0, 64.0, 0.0],
	[2420.0, 64.0, 0.6],
	[4080.0, 64.0, 1.2],
	[5640.0, 128.0, 0.4],
	[7420.0, 128.0, 1.0],
]
# Semak berduri statis: [x pusat].
const THORNS := [1120.0, 3420.0, 6960.0, 8520.0]
const PORTAL_X := 9360.0

var _cave_bg: Sprite2D
var _foreground_layers: Array[ParallaxLayer] = []
var _in_cave := false
var _player: Player
var _hud: Hud
var _heal_ring: HealRing
var _finished := false
var _tut_shown := {}
var _pedagang_greeted := false


func _ready() -> void:
	GameState.reset_run()
	_build_background()
	_build_terrain()
	_build_platforms()
	_build_bounce_platforms()
	_build_tutorials()
	_build_terrain_accents()
	_build_decor()
	_build_cave()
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
	get_viewport().size_changed.connect(_fit_cave_background)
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
		get_viewport().size_changed.connect(_fit_village_layer.bind(layer, sprite))
		_fit_village_layer(layer, sprite)
	return layer


func _fit_village_layer(layer: ParallaxLayer, sprite: Sprite2D) -> void:
	# Pada mode expand, tinggi viewport bisa melebihi 720 px.
	var size := sprite.texture.get_size()
	var factor := get_viewport_rect().size.y / size.y
	sprite.scale = Vector2.ONE * factor
	layer.motion_mirroring = Vector2(size.x * factor, 0.0)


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


func _build_platforms() -> void:
	var tex := load(PLATFORMS + "platform_wooden.png") as Texture2D
	var platforms := WOOD_PLATFORMS.duplicate()
	# Tiap papan menyisakan celah di sisi berlawanan untuk turun tanpa keyboard.
	for x in SHAFTS:
		for step in 8:
			var px := int(x) + (60 if step % 2 == 0 else -60)
			var py := 13 * TILE + step * 104
			platforms.append([px, py])
			if step > 0:
				_add_collectible(Collectible.Kind.SPIRIT, [px, py - 52])
	for p in platforms:
		var body := StaticBody2D.new()
		body.collision_layer = Player.ONE_WAY_LAYER
		body.collision_mask = 0
		body.position = Vector2(p[0], p[1])
		var sprite := Sprite2D.new()
		sprite.texture = tex
		sprite.centered = false
		sprite.position = Vector2(-tex.get_width() * 0.5, -2.0)
		body.add_child(sprite)
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = Vector2(tex.get_width() - 12.0, 10.0)
		shape.shape = box
		shape.position = Vector2(0.0, 5.0)
		shape.one_way_collision = true
		body.add_child(shape)
		add_child(body)


func _build_cave() -> void:
	for x in [3020, 4280, 6280]:
		var checkpoint := Checkpoint.new()
		checkpoint.position = Vector2(x, _ground_y_at(x, CAVE_SEGMENTS))
		add_child(checkpoint)
	for x in [2500, 3780, 4624, 5130, 5860, 6820]:
		var spikes := Hazard.new()
		spikes.mode = Hazard.Mode.SPIKES
		spikes.position = Vector2(x, _ground_y_at(x, CAVE_SEGMENTS))
		spikes.width = 64.0
		spikes.phase_offset = float(x % 3) * 0.6
		add_child(spikes)
	for x in [1860, 2370, 3140, 3630, 4330, 4920, 5480, 6070, 6610, 7200]:
		_place_at(FOREST_PROPS + "glowing_mushrooms.png", x, _ground_y_at(x, CAVE_SEGMENTS), 0.34)
	for x in [2140, 2590, 3280, 3880, 4520, 5010, 5720, 6550, 6890]:
		_place_at(FOREST_PROPS + "mossy_rocks.png", x, _ground_y_at(x, CAVE_SEGMENTS), 0.55)
	for x in SHAFTS:
		_place_at(PROPS + "oil_lantern_01.png", x + 40, 1664.0, 0.60)
		_place_at(PROPS + "oil_lantern_01.png", x + 110, 832.0, 0.40)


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
		_hud.show_message("Kampung Sunyi", 1.5)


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


func _process(_delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	_update_cave()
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
			_hud.show_message(str(t[1]), 3.5)
	if not _pedagang_greeted:
		var py := _ground_y_at(PEDAGANG_TUYUL_X)
		if absf(_player.global_position.x - PEDAGANG_TUYUL_X) < 95.0 and absf(_player.global_position.y - py) < 120.0:
			_pedagang_greeted = true
			_hud.show_message("Pedagang Tuyul: Hati-hati! Raja Tuyul & pasukannya menjaga ujung kampung.", 4.0)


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
