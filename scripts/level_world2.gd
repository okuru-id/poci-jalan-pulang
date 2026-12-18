@tool
extends Node2D
## World 2 - Hutan Bambu (Expanded Vertical Layout ala Hollow Knight).
## Panjang 9600 px dengan kanopi bambu atas, ngarai kabut bawah, dan tebing kuil.
## Platform bambu bersifat one-way dan bisa ditembus turun dengan S/Bawah + Spasi.

const TILE := 64
const GROUND_TOP := 576.0
const LEVEL_WIDTH := 9600.0
const LEVEL_TOP := -240.0
const LEVEL_BOTTOM := 1160.0
const BOTTOM_ROW := 21 # 21*64 = 1344 > LEVEL_BOTTOM, tanah menyambung penuh ke bawah layar
const KILL_Y := 1320.0
const BG_SCALE := 720.0 / 1080.0

const BG := "res://assets/worlds/world-2-bamboo_forest/backgrounds/bg_forest_"
const PROPS_FOREST := "res://assets/worlds/world-2-bamboo_forest/props/env_forest_"
const ENVS_FOREST := "res://assets/worlds/world-2-bamboo_forest/environments/env_forest_"
const PROPS_VILLAGE := "res://assets/worlds/world-1-village/props/env_village_"
const PLATFORM_TEX := "res://assets/platforms/platform_bamboo.png"
const TERRAIN_TEX := "res://assets/worlds/world-2-bamboo_forest/tilesets/tileset_forest_terrain.png"
const GRASS_OVERHANG := 10.0

const GRASS_TILES := [Vector2i(1, 0), Vector2i(2, 0)]
const SOIL_TILES := [Vector2i(1, 1), Vector2i(2, 1)]
const GRASS_PATTERN := [0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0]
const SOIL_PATTERN := [0, 1, 0, 1, 0, 1, 0, 1]
const MUSIC := "res://assets/audio/music/music_world_bamboo_forest.ogg"
const BOSS_MUSIC := "res://assets/audio/music/music_boss_forest.ogg"
const AMBIENT := "res://assets/audio/ambient/ambient_bamboo_movement.ogg"

const SPAWN := Vector2(120.0, GROUND_TOP - 36.0)

# Segmen tanah bertingkat: [kolom_awal, kolom_akhir, baris_atas, tebal_baris].
# top_row * 64 = y permukaan: 6->384, 7->448, 8->512, 9->576, 11->704, 14->896.
const GROUND_SEGMENTS := [
	[0, 20, 9, 5],      # Zona 1: Gerbang Hutan Bambu (x 0..1344, y=576)
	[23, 33, 9, 6],     # Zona 2a: Kuil Pertama (x 1472..2176, y=576)
	[34, 45, 7, 8],     # Zona 2b: Teras Hutan Atas (x 2176..2944, y=448)
	[46, 74, 13, 5],    # Zona 3: Ngarai Kabut Bawah (x 2944..4800, y=832)
	[75, 92, 9, 7],     # Zona 4a: Lembah Bambu Tengah (x 4800..5952, y=576)
	[95, 112, 6, 9],    # Zona 4b: Tebing Kuil Tinggi (x 6080..7232, y=384)
	[115, 129, 11, 5],  # Zona 5a: Cekungan Hutan Dalam (x 7360..8320, y=704)
	[132, 149, 8, 7],   # Zona 5b: Dataran Kuil Akhir (x 8448..9600, y=512)
]

# Platform bambu one-way (naik ke kanopi & turun dengan S/Bawah + Spasi).
const BAMBOO_PLATFORMS := [
	# Zona 1: tangga bambu naik ke kanopi rendah
	[860, 492], [1100, 404], [880, 316],
	# Zona 2: naik dari y=576 ke teras y=448 + rute kanopi tinggi (y=190..110)
	[2080, 504],
	[2320, 344], [2580, 250], [2820, 160],
	# Zona 3: jembatan kanopi atas di atas ngarai (drop-through ke tingkat tengah / y=832!)
	[3080, 448], [3360, 370], [3660, 290], [3960, 350], [4260, 430], [4540, 500],
	# Zona 3: tingkat tengah ngarai (mengisi ruang antara kanopi & dasar y=832) + poros naik-turun
	[3080, 590], [3080, 720],
	[3440, 590], [3760, 540], [4080, 600],
	[4540, 740], [4680, 650], [4540, 570],
	# Zona 4: panjat tebing dari y=576 ke tebing tinggi y=384 + cabang kanopi atas
	[5840, 492], [6000, 412],
	[6420, 286], [6700, 200], [6960, 120],
	# Zona 5: turun ke cekungan y=704 & naik kembali ke dataran kuil y=512
	[7300, 500], [7300, 610],
	[8220, 616], [8380, 540],
	[8760, 416], [9020, 336],
]

# Jamur pantul Pogo: [x tengah, y permukaan atas].
const BOUNCE_PLATFORMS := [
	[1408, 490],             # Pogo lintas jurang Zona 1 -> 2
	[1960, 460], [2200, 310], # Pogo ekspres menuju kanopi atas Zona 2
	[3620, 756],             # Pogo dari dasar ngarai Zona 3 ke tingkat tengah
	[4380, 756],             # Pogo bantu naik di sisi timur ngarai Zona 3
	[5960, 510],             # Pogo ekspres ke tebing tinggi Zona 4
	[8384, 640],             # Pogo lintas celah ke dataran akhir Zona 5
]
const BOUNCE_SOUL := [2820, 70] # Golden Soul di pucuk kanopi Zona 2

# Dekorasi darat: [path penuh, x, skala]. Y diambil otomatis dari tanah segmennya.
const DECOR := [
	[ENVS_FOREST + "bamboo_01.png", 300, 0.5],
	[PROPS_FOREST + "small_flowers.png", 520, 0.4],
	[PROPS_FOREST + "glowing_mushrooms.png", 760, 0.35],
	[ENVS_FOREST + "shrine.png", 1720, 0.35],
	[PROPS_FOREST + "small_flowers.png", 2320, 0.4],
	[PROPS_FOREST + "fallen_bamboo.png", 2680, 0.4],
	# Dasar ngarai kabut (y=896)
	[PROPS_FOREST + "glowing_mushrooms.png", 3420, 0.4],
	[PROPS_FOREST + "fallen_bamboo.png", 3760, 0.4],
	[ENVS_FOREST + "bamboo_01.png", 4080, 0.5],
	[PROPS_FOREST + "small_flowers.png", 4280, 0.4],
	# Lembah tengah & tebing kuil (y=576 -> 384)
	[PROPS_FOREST + "glowing_mushrooms.png", 5160, 0.4],
	[PROPS_FOREST + "small_flowers.png", 5600, 0.4],
	[ENVS_FOREST + "bamboo_02.png", 6320, 0.5],
	[PROPS_FOREST + "fallen_bamboo.png", 6880, 0.4],
	# Cekungan dalam & dataran akhir (y=704 -> 512)
	[PROPS_FOREST + "glowing_mushrooms.png", 7720, 0.4],
	[PROPS_FOREST + "small_flowers.png", 8080, 0.4],
	[ENVS_FOREST + "bamboo_02.png", 8680, 0.5],
	[PROPS_FOREST + "small_flowers.png", 8940, 0.4],
	[ENVS_FOREST + "shrine.png", 9120, 0.35],
]

# Dekorasi di atas jembatan bambu (lumut, jamur, bunga malam agar kanopi terasa hidup):
const PLATFORM_DECOR := [
	[PROPS_FOREST + "small_flowers.png", 1055, 404, 0.28],
	[PROPS_FOREST + "glowing_mushrooms.png", 2535, 250, 0.24],
	[PROPS_FOREST + "mossy_rocks.png", 3400, 590, 0.30],
	[PROPS_FOREST + "glowing_mushrooms.png", 3800, 540, 0.26],
	[PROPS_FOREST + "small_flowers.png", 4040, 600, 0.28],
	[PROPS_FOREST + "glowing_mushrooms.png", 3705, 290, 0.24],
	[PROPS_FOREST + "small_flowers.png", 6660, 200, 0.28],
]

# Rumpun kunang-kunang hidup: [x pusat, y tengah melayang].
const FIREFLIES := [
	[1720.0, 485.0],  # dekat kuil pertama (y=576)
	[2580.0, 340.0],  # teras & kanopi atas (y=448)
	[3480.0, 515.0],  # tingkat tengah ngarai (isi udara!)
	[3960.0, 520.0],  # tingkat tengah timur ngarai
	[3560.0, 745.0],  # ngarai kabut bawah (y=832)
	[4260.0, 750.0],  # sisi timur ngarai (y=832)
	[5360.0, 490.0],  # lembah tengah (y=576)
	[6660.0, 265.0],  # tebing tinggi & kanopi (y=384)
	[7860.0, 615.0],  # cekungan dalam (y=704)
	[9120.0, 420.0],  # kuil akhir (y=512)
]
const FIREFLY_REGIONS := [
	Rect2(196, 0, 56, 55),
	Rect2(4, 51, 56, 55),
	Rect2(102, 110, 57, 55),
	Rect2(199, 167, 56, 56),
	Rect2(0, 199, 56, 55),
]

const TUTORIALS := [
	[430.0, "Hutan Bambu. Awas Genderuwo! Kumpulkan Spirit untuk Ludah Pocong (F/C) & Mode Marah (R)."],
	[1040.0, "Tahan S/Bawah + Spasi di platform bambu untuk turun ke jalur bawah."],
	[2440.0, "Pilih jalur kanopi atas atau turun ke Ngarai Kabut di bawah!"],
]

# Teks papan yang sama dalam bahasa gerakan joystick untuk perangkat sentuh.
const TOUCH_TUTORIALS := {
	0: "Hutan Bambu. Awas Genderuwo! Kumpulkan Spirit lalu ketuk SKILL untuk Ludah Pocong.",
	1: "Tarik joystick kiri ke bawah di platform bambu untuk turun ke jalur bawah.",
}

# Sulur gantung ditempatkan tepat di bawah jembatan bambu atas & tengah: [x, y_atas, skala].
const VINES := [
	[1100.0, 422.0, 0.32],
	[2580.0, 268.0, 0.34],
	[3360.0, 388.0, 0.36],
	[3660.0, 308.0, 0.38],
	[3960.0, 368.0, 0.36],
	[3440.0, 608.0, 0.32],
	[3760.0, 558.0, 0.34],
	[4080.0, 618.0, 0.32],
	[6700.0, 218.0, 0.34],
	[8760.0, 434.0, 0.30],
]

const SPIRITS := [
	# Zona 1
	[360, 520], [460, 520], [560, 520],
	[860, 432], [1100, 344], [880, 256],
	# Zona 2 (kanopi & teras y=448)
	[1620, 520], [1860, 520],
	[2320, 284], [2580, 190], [2820, 100],
	[2460, 392], [2600, 392],
	# Zona 3 (jembatan kanopi, tingkat tengah, & ngarai bawah y=832)
	[3360, 310], [3660, 230], [3960, 290], [4260, 370],
	[3440, 530], [3760, 480], [4080, 540],
	[3340, 776], [3480, 776], [3620, 776], [3760, 776], [3900, 776],
	[4540, 680], [4680, 590],
	# Zona 4 (lembah tengah & tebing tinggi y=384)
	[5240, 520], [5460, 520],
	[6420, 226], [6700, 140], [6960, 60],
	[6520, 328], [6660, 328],
	# Zona 5 (cekungan y=704 & dataran akhir y=512)
	[7640, 648], [7820, 648], [8000, 648],
	[8760, 356], [9020, 276], [9180, 456],
]
const HEARTS := [[3880, 776], [6960, 30], [8020, 648]]
const SOULS := [[3660, 185], [4180, 776], [9020, 240]]

# Musuh World 2: Genderuwo [x awal, batas kiri, batas kanan, Genderuwo.Variant].
const GENDERUWOS := [
	[720, 520, 980, Genderuwo.Variant.NORMAL],    # Zona 1 (y=576)
	[2560, 2260, 2860, Genderuwo.Variant.NORMAL], # Zona 2b teras atas (y=448)
	[3640, 3360, 3900, Genderuwo.Variant.ELDER],  # Zona 3 ngarai bawah (y=896, 3 HP)
	[4260, 4080, 4460, Genderuwo.Variant.NORMAL], # Zona 3 sisi timur ngarai (y=896)
	[5400, 5140, 5620, Genderuwo.Variant.NORMAL], # Zona 4a lembah tengah (y=576)
	[6620, 6320, 6760, Genderuwo.Variant.ELDER],  # Zona 4b tebing tinggi (y=384, 3 HP)
	[7740, 7560, 7880, Genderuwo.Variant.NORMAL], # Zona 5a cekungan dalam (y=704)
]
const CHECKPOINTS := [1540.0, 3200.0, 4960.0, 6200.0, 7480.0, 8520.0]

const SPIKES := [
	[1160.0, 64.0, 0.0],
	[3980.0, 128.0, 0.5],
	[5720.0, 128.0, 1.1],
	[6840.0, 64.0, 1.7],
	[7940.0, 64.0, 0.8],
]
const BOSS_POS_X := 9020.0
const BOSS_ARENA_MIN_X := 8560.0
const BOSS_ARENA_MAX_X := 9320.0
const PORTAL_X := 9460.0

var _player: Player
var _hud: Hud
var _heal_ring: HealRing
var _finished := false
var _tut_shown := {}
var _fireflies: Array[Dictionary] = []
var _firefly_time := 0.0
var _editor_preview_built := false


func _build_editor_preview() -> void:
	# Hanya membangun lapisan visual agar peta terlihat di viewport 2D editor.
	if not is_inside_tree():
		return
	_editor_preview_built = true
	for child in get_children():
		child.free()
	_fireflies.clear()
	_build_background()
	_build_terrain()
	_build_platforms()
	_build_bounce_platforms()
	_build_terrain_accents()
	_build_decor()
	_build_fireflies()
	_build_vines()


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
	_build_fireflies()
	_build_vines()
	_build_pickups()
	_build_hazards()
	_build_enemies()
	_build_checkpoints()
	_build_exit()
	_build_player()
	_heal_ring = HealRing.new()
	add_child(_heal_ring)
	_player.heal_progress_changed.connect(_on_heal_progress_changed)
	_build_ui()
	AudioManager.play_music(MUSIC, -9.0)
	AudioManager.play_ambient(AMBIENT, -18.0)
	_hud.show_message("Hutan Bambu", 2.5)


func _ground_y_at(x: float) -> float:
	for seg in GROUND_SEGMENTS:
		var left := float(seg[0] * TILE)
		var right := float((seg[1] + 1) * TILE)
		if x >= left and x <= right:
			return float(seg[2] * TILE)
	return GROUND_TOP


# ------------------------------------------------------------ background ----

func _build_background() -> void:
	var bg := ParallaxBackground.new()
	add_child(bg)
	# Layer hasil Nano Banana: langit + bulan, bambu tepi, kabut tipis,
	# dan daun depan yang jarang (tengah layar dibiarkan kosong).
	_add_parallax(bg, "sky", 0.0, 1.0)
	_add_parallax(bg, "dense_silhouettes", 0.35, 0.85)
	_add_parallax(bg, "fog", 0.6, 0.18)
	_add_parallax(bg, "foreground_leaves", 0.5, 0.4)


func _add_parallax(parent: ParallaxBackground, bg_name: String, motion_x: float, alpha := 1.0) -> void:
	var tex := load(BG + bg_name + ".png") as Texture2D
	var layer := ParallaxLayer.new()
	layer.motion_scale = Vector2(motion_x, 0.0)
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.scale = Vector2.ONE * BG_SCALE
	sprite.modulate.a = alpha
	layer.add_child(sprite)
	layer.motion_mirroring = Vector2(tex.get_width() * BG_SCALE, 0.0)
	parent.add_child(layer)


# --------------------------------------------------------------- terrain ----

func _build_terrain() -> void:
	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(TILE, TILE)
	var source := TileSetAtlasSource.new()
	source.texture = load(TERRAIN_TEX)
	source.texture_region_size = Vector2i(TILE, TILE)
	tile_set.add_source(source, 0)
	for cell in GRASS_TILES + SOIL_TILES + [
		Vector2i(0, 0), Vector2i(0, 1), Vector2i(0, 2),
		Vector2i(3, 0), Vector2i(3, 1), Vector2i(3, 2),
	]:
		if not source.has_tile(cell):
			source.create_tile(cell)

	var layer := TileMapLayer.new()
	layer.tile_set = tile_set
	layer.position.y = -GRASS_OVERHANG
	add_child(layer)

	# Kumpulkan seluruh sel tanah hingga BOTTOM_ROW agar tidak ada tepi bawah melayang
	# dan segmen bertingkat yang bersentuhan menyatu mulus (autotile 2D).
	var occupied := {}
	for seg in GROUND_SEGMENTS:
		var first: int = seg[0]
		var last: int = seg[1]
		var top_row: int = seg[2]
		for col in range(first, last + 1):
			for row in range(top_row, BOTTOM_ROW):
				occupied[Vector2i(col, row)] = true
		var width := (last - first + 1) * TILE
		var depth_px := (BOTTOM_ROW - top_row) * TILE
		_add_solid(Rect2(first * TILE, top_row * TILE, width, depth_px))

	for pos: Vector2i in occupied.keys():
		var col := pos.x
		var row := pos.y
		var has_up := occupied.has(Vector2i(col, row - 1))
		var has_left := occupied.has(Vector2i(col - 1, row))
		var has_right := occupied.has(Vector2i(col + 1, row))
		var has_up_left := occupied.has(Vector2i(col - 1, row - 1))
		var has_up_right := occupied.has(Vector2i(col + 1, row - 1))
		var cell: Vector2i
		if not has_up:
			if not has_left:
				cell = Vector2i(0, 0)
			elif not has_right:
				cell = Vector2i(3, 0)
			else:
				cell = GRASS_TILES[GRASS_PATTERN[col % GRASS_PATTERN.size()]]
		else:
			if not has_left:
				cell = Vector2i(0, 1)
			elif not has_right:
				cell = Vector2i(3, 1)
			elif has_left and not has_up_left:
				cell = Vector2i(0, 2)
			elif has_right and not has_up_right:
				cell = Vector2i(3, 2)
			else:
				var index: int = (col + row * 4) % SOIL_PATTERN.size()
				cell = SOIL_TILES[SOIL_PATTERN[index]]
		layer.set_cell(pos, 0, cell)

	_add_solid(Rect2(-60.0, -600.0, 60.0, 2400.0))
	_add_solid(Rect2(LEVEL_WIDTH, -600.0, 60.0, 2400.0))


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
	var tex := load(PLATFORM_TEX) as Texture2D
	for p in BAMBOO_PLATFORMS:
		var body := StaticBody2D.new()
		body.collision_layer = Player.ONE_WAY_LAYER
		body.collision_mask = 0
		body.position = Vector2(p[0], p[1])
		var sprite := Sprite2D.new()
		sprite.texture = tex
		sprite.centered = false
		# Permukaan batang bambu di tekstur mulai di y=8..9 (di atasnya hanya daun ujung kanan),
		# jadi sprite digeser -10 px agar kaki Poci menapak pas di atas batang bambu.
		sprite.position = Vector2(-tex.get_width() * 0.5, -10.0)
		body.add_child(sprite)
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = Vector2(tex.get_width() - 12.0, 10.0)
		shape.shape = box
		shape.position = Vector2(0.0, 5.0)
		shape.one_way_collision = true
		body.add_child(shape)
		add_child(body)


# ------------------------------------------------------------- gameplay ----

func _build_bounce_platforms() -> void:
	for p in BOUNCE_PLATFORMS:
		var b := BouncePlatform.new()
		b.position = Vector2(p[0], p[1])
		add_child(b)


func _build_tutorials() -> void:
	for i in TUTORIALS.size():
		var t: Array = TUTORIALS[i]
		_place_on_ground(PROPS_VILLAGE + "sign_01.png", t[0], 0.5)


func _build_terrain_accents() -> void:
	# Batu berlumut & rumput bunga di setiap sudut kaki tebing (pertemuan teras rendah & tebing tinggi)
	# serta aksen batu/rumput di sepanjang permukaan tanah Hutan Bambu.
	var rng := RandomNumberGenerator.new()
	rng.seed = 202
	for i in GROUND_SEGMENTS.size() - 1:
		var a: Array = GROUND_SEGMENTS[i]
		var b: Array = GROUND_SEGMENTS[i + 1]
		if a[1] + 1 != b[0] or a[2] == b[2]:
			continue
		var seam_x := float(b[0] * TILE)
		if a[2] > b[2]:
			_place_on_ground(PROPS_FOREST + "mossy_rocks.png", seam_x - 34.0, 0.38)
			_place_on_ground(PROPS_FOREST + "small_flowers.png", seam_x - 74.0, 0.30)
		else:
			_place_on_ground(PROPS_FOREST + "mossy_rocks.png", seam_x + 34.0, 0.38)
			_place_on_ground(PROPS_FOREST + "small_flowers.png", seam_x + 74.0, 0.30)

	var accents := [
		["mossy_rocks.png", 0.34],
		["small_flowers.png", 0.30],
	]
	for seg in GROUND_SEGMENTS:
		var left := float(seg[0] * TILE) + 84.0
		var right := float((seg[1] + 1) * TILE) - 84.0
		var x := left + rng.randf_range(30.0, 110.0)
		while x < right:
			if _is_clear_for_accent(x):
				var pick: Array = accents[rng.randi() % accents.size()]
				_place_on_ground(PROPS_FOREST + pick[0], x, float(pick[1]) * rng.randf_range(0.86, 1.10))
			x += rng.randf_range(240.0, 340.0)


func _is_clear_for_accent(x: float) -> bool:
	if absf(x - PORTAL_X) < 110.0:
		return false
	for cp in CHECKPOINTS:
		if absf(x - float(cp)) < 68.0:
			return false
	for sp in SPIKES:
		if absf(x - float(sp[0])) < float(sp[1]) * 0.5 + 42.0:
			return false
	return true


func _build_decor() -> void:
	for d in DECOR:
		_place_on_ground(d[0], d[1], d[2])
	for p in PLATFORM_DECOR:
		_place_at(p[0], float(p[1]), float(p[2]), float(p[3]))


func _build_fireflies() -> void:
	var sheet := load(PROPS_FOREST + "firefly_cluster.png") as Texture2D
	if sheet == null:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 2026
	for cluster in FIREFLIES:
		var cx: float = cluster[0]
		var cy: float = cluster[1]
		for region in FIREFLY_REGIONS:
			var atlas := AtlasTexture.new()
			atlas.atlas = sheet
			atlas.region = region
			var sprite := Sprite2D.new()
			sprite.texture = atlas
			var base_scale := rng.randf_range(0.45, 0.65)
			sprite.scale = Vector2.ONE * base_scale
			var origin := Vector2(cx + rng.randf_range(-56.0, 56.0), cy + rng.randf_range(-42.0, 42.0))
			sprite.position = origin
			sprite.z_index = 1
			add_child(sprite)
			_fireflies.append({
				"sprite": sprite,
				"origin": origin,
				"amp_x": rng.randf_range(22.0, 52.0),
				"amp_y": rng.randf_range(12.0, 28.0),
				"freq_x": rng.randf_range(0.55, 1.15),
				"freq_y": rng.randf_range(0.85, 1.65),
				"phase_x": rng.randf_range(0.0, TAU),
				"phase_y": rng.randf_range(0.0, TAU),
				"pulse_freq": rng.randf_range(1.6, 3.2),
				"pulse_phase": rng.randf_range(0.0, TAU),
				"base_scale": base_scale,
			})


func _build_vines() -> void:
	var tex := load(PROPS_FOREST + "hanging_vines.png") as Texture2D
	for v in VINES:
		var sprite := Sprite2D.new()
		sprite.texture = tex
		sprite.centered = false
		sprite.scale = Vector2.ONE * v[2]
		sprite.position = Vector2(v[0] - tex.get_width() * 0.5 * v[2], v[1])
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


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if not _editor_preview_built and is_inside_tree():
			_build_editor_preview()
		return
	_firefly_time += delta
	for f in _fireflies:
		var sprite: Sprite2D = f["sprite"]
		var origin: Vector2 = f["origin"]
		var ax: float = f["amp_x"]
		var ay: float = f["amp_y"]
		var fx: float = f["freq_x"]
		var fy: float = f["freq_y"]
		var px: float = f["phase_x"]
		var py: float = f["phase_y"]
		var t_x := _firefly_time * fx + px
		var t_y := _firefly_time * fy + py
		sprite.position = origin + Vector2(sin(t_x) * ax, cos(t_y) * ay)
		sprite.flip_h = cos(t_x) > 0.0
		var pulse := 0.5 + 0.5 * sin(_firefly_time * float(f["pulse_freq"]) + float(f["pulse_phase"]))
		sprite.modulate.a = lerpf(0.35, 1.0, pulse)
		sprite.scale = Vector2.ONE * (float(f["base_scale"]) * lerpf(0.90, 1.12, pulse))

	if _player == null or not is_instance_valid(_player):
		return
	if is_instance_valid(_heal_ring):
		_heal_ring.global_position = _player.global_position + Vector2(0.0, -20.0)
	for i in TUTORIALS.size():
		if _tut_shown.has(i):
			continue
		var t: Array = TUTORIALS[i]
		var tx := float(t[0])
		var ty := _ground_y_at(tx)
		if absf(_player.global_position.x - tx) < 90.0 and absf(_player.global_position.y - ty) < 140.0:
			_tut_shown[i] = true
			var tutorial_text := str(t[1])
			if TouchControls.is_touch_layout_active():
				tutorial_text = str(TOUCH_TUTORIALS.get(i, tutorial_text))
			_hud.show_message(tutorial_text, 3.5)


func _on_heal_progress_changed(progress: float) -> void:
	if is_instance_valid(_heal_ring):
		_heal_ring.progress = progress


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
	for g in GENDERUWOS:
		var e := Genderuwo.new()
		e.variant = g[3]
		e.position = Vector2(g[0], _ground_y_at(g[0]))
		e.patrol_min_x = g[1]
		e.patrol_max_x = g[2]
		add_child(e)

	# Boss World 2: Raja Genderuwo di dataran kuil akhir.
	var boss := RajaGenderuwo.new()
	boss.position = Vector2(BOSS_POS_X, _ground_y_at(BOSS_POS_X))
	boss.patrol_min_x = BOSS_ARENA_MIN_X
	boss.patrol_max_x = BOSS_ARENA_MAX_X
	boss.boss_engaged.connect(_on_boss_engaged)
	boss.boss_defeated.connect(_on_boss_defeated)
	add_child(boss)


func _on_boss_engaged() -> void:
	AudioManager.play_music(BOSS_MUSIC, -7.0)
	if is_instance_valid(_hud):
		_hud.show_message("Raja Genderuwo terbangun!", 3.0)


func _on_boss_defeated() -> void:
	AudioManager.play_music(MUSIC, -9.0)
	if is_instance_valid(_hud):
		_hud.show_message("Raja Genderuwo dikalahkan! Menuju portal...", 3.5)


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


func _build_exit() -> void:
	var portal := ExitPortal.new()
	portal.position = Vector2(PORTAL_X, _ground_y_at(PORTAL_X))
	portal.reached.connect(_on_exit_reached)
	add_child(portal)


func _build_player() -> void:
	_player = Player.new()
	_player.position = SPAWN
	_player.kill_y_override = KILL_Y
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
	_hud.show_message("Hutan Bambu selesai! Skor %d — World 3 belum dibuat." % GameState.score, 6.0)
