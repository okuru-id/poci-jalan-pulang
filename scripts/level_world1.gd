extends Node2D
## World 1 - Kampung Sunyi (Phase 1 Core Prototype).
## Level dibangun lewat kode dari aset yang ada, jadi tata letak mudah diubah
## lewat konstanta dan array di bawah.

const TILE := 64
const GROUND_TOP := 576.0
const LEVEL_WIDTH := 6400.0
const LEVEL_HEIGHT := 720.0
const BG_SCALE := 720.0 / 1080.0

const BG := "res://assets/backgrounds/village/bg_village_"
const PROPS := "res://assets/props/village/env_village_"
const ENVS := "res://assets/environments/village/env_village_"
const PLATFORMS := "res://assets/platforms/"
const TERRAIN_TEX := "res://assets/tilesets/tileset_village_terrain.png"
const GRASS_OVERHANG := 10.0 # Ujung daun di atas garis pijakan, dalam piksel.
const GRASS_TILES := [Vector2i(1, 0), Vector2i(4, 0), Vector2i(5, 0)]
const SOIL_TILES := [Vector2i(1, 1), Vector2i(4, 2), Vector2i(5, 2)]
const GRASS_PATTERN := [0, 1, 0, 0, 2, 0, 1, 0, 1, 0, 0, 2, 0]
const SOIL_PATTERN := [0, 1, 0, 2, 0, 1, 2, 0, 1, 0, 2]
const MUSIC := "res://assets/audio/music/music_world_village.ogg"
const AMBIENT := "res://assets/audio/ambient/ambient_village_night.ogg"

const SPAWN := Vector2(120.0, GROUND_TOP - 36.0) # 36 = Player.HALF_HEIGHT (dihindari di const)

# Segmen tanah (kolom tile, inklusif). Celah 2 tile = jurang yang harus dilompati.
const GROUND_SEGMENTS := [[0, 23], [26, 41], [44, 62], [65, 80], [83, 99]]

# Platform kayu one-way: [x tengah, y atas].
const WOOD_PLATFORMS := [
	[1000, 504], [1240, 440],
	[2100, 504], [2330, 432],
	[3050, 504], [3250, 432], [3450, 360], [3700, 432],
	[4550, 490], [4850, 420],
	[5500, 504],
]

# Dekorasi: [berkas props/environments, x, skala, "p"=props | "e"=environments].
const DECOR := [
	["house_01", 560, 0.55, "e"], ["frangipani_tree_01", 880, 0.6, "e"],
	["sign_01", 230, 0.5, "p"], ["bush_01", 330, 0.6, "p"], ["wooden_fence_01", 700, 0.6, "p"],
	["oil_lantern_01", 1120, 0.6, "p"], ["wooden_barrel_01", 1320, 0.6, "p"],
	["old_well", 1900, 0.55, "e"], ["clay_pot_01", 2020, 0.6, "p"], ["tall_grass_01", 2200, 0.6, "p"],
	["abandoned_house", 2460, 0.55, "e"], ["broken_cart_01", 2620, 0.6, "p"],
	["coconut_tree_01", 2930, 0.6, "e"], ["rocks_large_01", 3300, 0.6, "p"], ["wooden_crate_01", 3560, 0.6, "p"],
	["house_02", 3800, 0.55, "e"], ["water_jar_01", 3960, 0.6, "p"],
	["banana_tree_01", 4300, 0.6, "e"], ["bamboo_fence_01", 4620, 0.6, "p"], ["bush_large_01", 4900, 0.6, "p"],
	["house_03", 5400, 0.55, "e"], ["tree_stump_01", 5640, 0.6, "p"], ["wild_flowers_01", 5800, 0.6, "p"],
	["gate", 6180, 0.6, "e"],
]

# Spirit energy: [x, y] (y = tengah koin).
const SPIRITS := [
	[360, 520], [460, 520], [560, 520], [660, 520], [760, 520],
	[940, 450], [1000, 430], [1060, 450],
	[1240, 380], [1600, 470],
	[1760, 520], [1860, 520], [2100, 440], [2330, 370], [2500, 520], [2600, 520],
	[2752, 480],
	[3050, 440], [3250, 370], [3450, 300],
	[3700, 370], [3850, 520], [3950, 520],
	[4096, 470],
	[4400, 520], [4550, 430], [4850, 360], [5000, 520], [5100, 520],
	[5248, 470], [5500, 440], [5650, 520], [5750, 520], [5850, 520],
]
const HEARTS := [[2450, 520], [4750, 330]]
const SOULS := [[3450, 250]]

# Tuyul patrol: [x awal, batas kiri, batas kanan].
const TUYULS := [
	[700, 500, 900], [2000, 1800, 2400], [3300, 3000, 3700],
	[4600, 4400, 5000], [5700, 5450, 6050],
]
const CHECKPOINTS := [1380.0, 2900.0, 4250.0]

# Duri tanah ber siklus: [x pusat, lebar, offset fase].
const SPIKES := [
	[1268.0, 64.0, 0.0], [2220.0, 64.0, 0.7], [3520.0, 64.0, 1.4],
	[4790.0, 128.0, 0.3], [6010.0, 64.0, 2.1],
]
# Semak berduri statis: [x pusat].
const THORNS := [1150.0, 5410.0]
const PORTAL_X := 6180.0

var _player: Player
var _hud: Hud
var _finished := false


func _ready() -> void:
	GameState.reset_run()
	_build_background()
	_build_terrain()
	_build_platforms()
	_build_decor()
	_build_pickups()
	_build_hazards()
	_build_enemies()
	_build_checkpoints()
	_build_exit()
	_build_player()
	_build_ui()
	AudioManager.play_music(MUSIC, -9.0)
	AudioManager.play_ambient(AMBIENT, -18.0)
	_hud.show_message("Kampung Sunyi", 2.5)


# ------------------------------------------------------------ background ----

func _build_background() -> void:
	var bg := ParallaxBackground.new()
	add_child(bg)
	_add_parallax(bg, "sky", 0.0)
	_add_parallax(bg, "moon", 0.02, 0.4, Vector2(820.0, 50.0), false)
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
	_add_parallax(fg, "foreground", 1.2)
	_add_parallax(fg, "foreground_leaves", 1.1)


func _add_parallax(parent: ParallaxBackground, bg_name: String, motion_x: float, \
		sprite_scale: float = BG_SCALE, pos: Vector2 = Vector2.ZERO, mirror: bool = true) -> void:
	var tex := load(BG + bg_name + ".png") as Texture2D
	var layer := ParallaxLayer.new()
	layer.motion_scale = Vector2(motion_x, 0.0)
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.scale = Vector2.ONE * sprite_scale
	sprite.position = pos
	layer.add_child(sprite)
	if mirror:
		layer.motion_mirroring = Vector2(tex.get_width() * sprite_scale, 0.0)
	parent.add_child(layer)


# --------------------------------------------------------------- terrain ----

func _build_terrain() -> void:
	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(TILE, TILE)
	var source := TileSetAtlasSource.new()
	source.texture = load(TERRAIN_TEX)
	source.texture_region_size = Vector2i(TILE, TILE)
	tile_set.add_source(source, 0)
	for cell in GRASS_TILES + SOIL_TILES:
		source.create_tile(cell)
	for x in [0, 2]:
		source.create_tile(Vector2i(x, 0))
		source.create_tile(Vector2i(x, 1))

	var layer := TileMapLayer.new()
	layer.tile_set = tile_set
	layer.position.y = -GRASS_OVERHANG
	add_child(layer)

	for seg in GROUND_SEGMENTS:
		var first: int = seg[0]
		var last: int = seg[1]
		var top_row := int(GROUND_TOP / TILE)
		for col in range(first, last + 1):
			for row in 3:
				var cell: Vector2i
				if col == first or col == last:
					cell = Vector2i(0 if col == first else 2, mini(row, 1))
				elif row == 0:
					cell = GRASS_TILES[GRASS_PATTERN[col % GRASS_PATTERN.size()]]
				else:
					# Geser pola tiap lapis agar batu tidak berjajar vertikal.
					var index: int = (col + (row - 1) * 4) % SOIL_PATTERN.size()
					cell = SOIL_TILES[SOIL_PATTERN[index]]
				layer.set_cell(Vector2i(col, top_row + row), 0, cell)
		# Satu collider per segmen (menghindari sambungan antar tile).
		var width := (last - first + 1) * TILE
		_add_solid(Rect2(first * TILE, GROUND_TOP, width, TILE * 3.0))

	_add_solid(Rect2(-60.0, -400.0, 60.0, 1600.0))
	_add_solid(Rect2(LEVEL_WIDTH, -400.0, 60.0, 1600.0))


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
	for p in WOOD_PLATFORMS:
		var body := StaticBody2D.new()
		body.collision_layer = 1
		body.collision_mask = 0
		body.position = Vector2(p[0], p[1])
		var sprite := Sprite2D.new()
		sprite.texture = tex
		sprite.centered = false
		sprite.position = Vector2(-tex.get_width() * 0.5, -2.0) # permukaan kayu mulai di y=2
		body.add_child(sprite)
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = Vector2(tex.get_width() - 12.0, 10.0)
		shape.shape = box
		shape.position = Vector2(0.0, 5.0)
		shape.one_way_collision = true
		body.add_child(shape)
		add_child(body)


# ----------------------------------------------------------------- decor ----

func _build_decor() -> void:
	for d in DECOR:
		if d[3] == "x":
			continue
		var path: String = (PROPS if d[3] == "p" else ENVS) + d[0] + ".png"
		_place_on_ground(path, d[1], d[2])


## Letakkan sprite dengan dasar piksel terbawahnya tepat di permukaan tanah.
func _place_on_ground(path: String, x: float, sprite_scale: float) -> void:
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
	sprite.position = Vector2(x - center_x * sprite_scale, GROUND_TOP + 4.0 - bottom * sprite_scale)
	sprite.z_index = -1
	add_child(sprite)


# ------------------------------------------------------------- gameplay ----

func _build_pickups() -> void:
	for p in SPIRITS:
		_add_collectible(Collectible.Kind.SPIRIT, p)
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
		e.position = Vector2(t[0], GROUND_TOP)
		e.patrol_min_x = t[1]
		e.patrol_max_x = t[2]
		add_child(e)


func _build_checkpoints() -> void:
	for x in CHECKPOINTS:
		var c := Checkpoint.new()
		c.position = Vector2(x, GROUND_TOP)
		add_child(c)


func _build_hazards() -> void:
	for s in SPIKES:
		var h := Hazard.new()
		h.mode = Hazard.Mode.SPIKES
		h.position = Vector2(s[0], GROUND_TOP)
		h.width = s[1]
		h.phase_offset = s[2]
		add_child(h)
	for x in THORNS:
		var h := Hazard.new()
		h.mode = Hazard.Mode.THORN_BUSH
		h.position = Vector2(x, GROUND_TOP)
		h.width = 128.0
		add_child(h)


func _build_exit() -> void:
	var portal := ExitPortal.new()
	portal.position = Vector2(PORTAL_X, GROUND_TOP)
	portal.reached.connect(_on_exit_reached)
	add_child(portal)


func _build_player() -> void:
	_player = Player.new()
	_player.position = SPAWN
	add_child(_player)

	var camera := Camera2D.new()
	camera.limit_left = 0
	camera.limit_right = int(LEVEL_WIDTH)
	camera.limit_top = 0
	camera.limit_bottom = int(LEVEL_HEIGHT)
	camera.position_smoothing_enabled = true
	camera.position_smoothing_speed = 8.0
	camera.position = Vector2(0.0, -40.0)
	_player.add_child(camera)


func _build_ui() -> void:
	_hud = Hud.new()
	add_child(_hud)
	add_child(TouchControls.new())
	GameState.checkpoint_reached.connect(func(_pos: Vector2) -> void: _hud.show_message("Checkpoint!", 1.0))


func _on_exit_reached() -> void:
	if _finished:
		return
	_finished = true
	_player.set_physics_process(false)
	_player.velocity = Vector2.ZERO
	_player.visible = false
	AudioManager.play_sfx("res://assets/audio/sfx/player/sfx_poci_victory.wav", -3.0)
	_hud.show_message("Kampung Sunyi selesai! Skor %d" % GameState.score, 6.0)
