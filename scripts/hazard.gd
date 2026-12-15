class_name Hazard
extends Area2D
## Hazard sentuh. Origin node = posisi kaki.
## - SPIKES: siklus aman -> warning -> aktif -> cooldown, duri naik-turun.
## - THORN_BUSH: selalu aktif.

enum Mode { SPIKES, THORN_BUSH }

const DIR := "res://assets/hazards/"
const SPIKE_SIZE := 64.0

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
		_add_sprite("hazard_thorn_bush.png", 0.0)
		_set_phase(Phase.ACTIVE)
	else:
		var count := maxi(int(ceil(width / SPIKE_SIZE)), 1)
		var left := -count * SPIKE_SIZE * 0.5
		for i in count:
			_add_sprite("hazard_ground_spikes_inactive.png", left + i * SPIKE_SIZE + SPIKE_SIZE * 0.5)
		_timer = fposmod(phase_offset, inactive_time + warning_time + active_time)
		_update_phase()


func _add_sprite(file: String, center_x: float) -> void:
	var tex := load(DIR + file) as Texture2D
	var sprite := Sprite2D.new()
	sprite.texture = tex
	sprite.centered = false
	sprite.position = Vector2(center_x - tex.get_width() * 0.5, -tex.get_height())
	add_child(sprite)
	_sprites.append(sprite)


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
	if _sprites.is_empty():
		return
	var file := "hazard_thorn_bush.png"
	match _phase:
		Phase.INACTIVE: file = "hazard_ground_spikes_inactive.png"
		Phase.WARNING: file = "hazard_ground_spikes_warning.png"
		Phase.ACTIVE: file = "hazard_ground_spikes_active.png"
	if mode == Mode.THORN_BUSH:
		return
	var tex := load(DIR + file) as Texture2D
	for sprite in _sprites:
		sprite.texture = tex


func is_dangerous() -> bool:
	return _phase == Phase.ACTIVE
