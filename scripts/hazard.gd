class_name Hazard
extends Area2D
## Hazard sentuh. Origin node = posisi kaki.
## - SPIKES: siklus aman -> warning -> aktif -> cooldown, duri naik-turun.
## - THORN_BUSH: selalu aktif.

enum Mode { SPIKES, THORN_BUSH }

const DIR := "res://assets/hazards/"
const SPIKE_SIZE := 64.0
const THORN_BUSH_SIZE := 128.0
const SPIKE_WARNING_TEXTURE := preload(DIR + "hazard_spike_warning_indicator.png")
const EMERALD_SPIKE_SHEET := "res://third_party/emerald_ruins/spike_trap.png"
const EMERALD_SPIKE_FRAME_SIZE := Vector2(128, 85)
const EMERALD_SPIKE_FRAME_COUNT := 6
const EMERALD_SPIKE_PHASE_FRAMES := [0, 2, 4]

@export var mode: Mode = Mode.SPIKES
@export var width := 64.0
@export var damage := 1
@export var active_time := 1.2
@export var warning_time := 0.5
@export var inactive_time := 1.4
## Geser fase siklus (detik) supaya deretan duri tidak serempak.
@export var phase_offset := 0.0

enum Phase { INACTIVE, WARNING, ACTIVE }

var _phase: Phase = Phase.INACTIVE
var _timer := 0.0
var _sprites: Array[Sprite2D] = []
var _spike_textures: Array[Texture2D] = []
var _spike_warning: Node2D
var _shape: CollisionShape2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	z_index = 0
	_shape = CollisionShape2D.new()
	var box := RectangleShape2D.new()
	if mode == Mode.THORN_BUSH:
		_shape.position = Vector2(0.0, -20.0)
		box.size = Vector2(width - 16.0, 40.0)
	else:
		_shape.position = Vector2(0.0, -18.0)
		box.size = Vector2(width - 8.0, 36.0)
	_shape.shape = box
	add_child(_shape)

	if mode == Mode.THORN_BUSH:
		var thorn_texture := preload(DIR + "hazard_thorn_bush.png")
		_add_sprite(thorn_texture, 0.0, THORN_BUSH_SIZE / thorn_texture.get_width())
		_set_phase(Phase.ACTIVE)
	else:
		_spike_textures = _load_spike_textures()
		var inactive_texture := _spike_textures[Phase.INACTIVE]
		var sprite_scale := SPIKE_SIZE / inactive_texture.get_width()
		var count := maxi(int(ceil(width / SPIKE_SIZE)), 1)
		var left := -count * SPIKE_SIZE * 0.5
		_spike_warning = Node2D.new()
		_spike_warning.hide()
		for i in count:
			var center_x := left + (i + 0.5) * SPIKE_SIZE
			_add_sprite(inactive_texture, center_x, sprite_scale)
			_add_spike_warning(center_x)
		add_child(_spike_warning)
		_timer = fposmod(phase_offset, inactive_time + warning_time + active_time)
		_update_phase()


func _load_spike_textures() -> Array[Texture2D]:
	var sheet := load(EMERALD_SPIKE_SHEET) as Texture2D if ResourceLoader.exists(EMERALD_SPIKE_SHEET) else null
	var expected_size := Vector2(
		EMERALD_SPIKE_FRAME_SIZE.x * EMERALD_SPIKE_FRAME_COUNT, EMERALD_SPIKE_FRAME_SIZE.y
	)
	if sheet == null or sheet.get_size() != expected_size:
		return [
			preload(DIR + "hazard_ground_spikes_inactive.png"),
			preload(DIR + "hazard_ground_spikes_warning.png"),
			preload(DIR + "hazard_ground_spikes_active.png"),
		]

	var textures: Array[Texture2D] = []
	for frame in EMERALD_SPIKE_PHASE_FRAMES:
		var texture := AtlasTexture.new()
		texture.atlas = sheet
		texture.region = Rect2(Vector2(frame * EMERALD_SPIKE_FRAME_SIZE.x, 0), EMERALD_SPIKE_FRAME_SIZE)
		texture.filter_clip = true
		textures.append(texture)
	return textures


func _add_sprite(texture: Texture2D, center_x: float, sprite_scale := 1.0) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.centered = false
	sprite.scale = Vector2.ONE * sprite_scale
	var size := texture.get_size() * sprite_scale
	sprite.position = Vector2(center_x - size.x * 0.5, -size.y)
	add_child(sprite)
	_sprites.append(sprite)


func _add_spike_warning(center_x: float) -> void:
	var chevron := Sprite2D.new()
	chevron.texture = SPIKE_WARNING_TEXTURE
	chevron.position = Vector2(center_x, -29.5)
	_spike_warning.add_child(chevron)


func _physics_process(delta: float) -> void:
	if mode == Mode.SPIKES:
		_timer += delta
		_update_phase()
	if _phase != Phase.ACTIVE:
		return
	for body in get_overlapping_bodies():
		if body is Player and not (body.state in [Player.State.DEAD, Player.State.RESPAWN]):
			body.take_damage(global_position.x, damage)


func _update_phase() -> void:
	if mode == Mode.THORN_BUSH:
		return
	var cycle := inactive_time + warning_time + active_time
	var t := fposmod(_timer, cycle)
	var new_phase: Phase
	if t < inactive_time:
		new_phase = Phase.INACTIVE
	elif t < inactive_time + warning_time:
		new_phase = Phase.WARNING
	else:
		new_phase = Phase.ACTIVE
	if new_phase != _phase:
		_set_phase(new_phase)


func _set_phase(new_phase: Phase) -> void:
	_phase = new_phase
	if mode == Mode.THORN_BUSH:
		return
	for sprite in _sprites:
		sprite.texture = _spike_textures[new_phase]
	_spike_warning.visible = new_phase == Phase.WARNING


func is_dangerous() -> bool:
	return _phase == Phase.ACTIVE
