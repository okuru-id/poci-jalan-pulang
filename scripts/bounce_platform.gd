class_name BouncePlatform
extends Node2D
## Platform pantul (target aman Poci Pogo). Origin node = permukaan atas
## platform. Poci yang jatuh ke atasnya memantul; menahan tombol lompat
## saat kontak memperkuat pantulan, dan pantulan bisa dirangkai.
## Badan StaticBody2D membuat pijakan; Area2D melingkar mendeteksi kontak
## dari atas karena StaticBody2D tidak punya daftar badan yang tumpang tindih.

const DEFAULT_TEX := "res://assets/platforms/platform_bounce_default.png"
const ACTIVE_TEX := "res://assets/platforms/platform_bounce_activated.png"
const TOP_OFFSET := 4.0 # permukaan atas sprite (bbox mulai di y=4)

var _sprite: Sprite2D
var _sprite_default: Texture2D
var _sprite_active: Texture2D
var _sensor: Area2D
var _cooldown := 0.0


func _ready() -> void:
	_sprite_default = load(DEFAULT_TEX) as Texture2D
	_sprite_active = load(ACTIVE_TEX) as Texture2D

	var body := StaticBody2D.new()
	body.collision_layer = 1
	body.collision_mask = 0
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2(_sprite_default.get_width() - 24.0, 20.0)
	shape.shape = box
	shape.position = Vector2(0.0, 10.0)
	body.add_child(shape)
	add_child(body)

	_sprite = Sprite2D.new()
	_sprite.texture = _sprite_default
	_sprite.centered = false
	_sprite.position = Vector2(-_sprite_default.get_width() * 0.5, -TOP_OFFSET)
	add_child(_sprite)

	_sensor = Area2D.new()
	_sensor.collision_layer = 0
	_sensor.collision_mask = 2
	_sensor.monitorable = false
	var sensor_shape := CollisionShape2D.new()
	var sensor_box := RectangleShape2D.new()
	sensor_box.size = Vector2(_sprite_default.get_width() - 24.0, 28.0)
	sensor_shape.shape = sensor_box
	sensor_shape.position = Vector2(0.0, 2.0)
	_sensor.add_child(sensor_shape)
	add_child(_sensor)


func _physics_process(delta: float) -> void:
	if _cooldown > 0.0:
		_cooldown -= delta
		if _cooldown <= 0.0:
			_sprite.texture = _sprite_default

	for body in _sensor.get_overlapping_bodies():
		if body is Player and _cooldown <= 0.0:
			_on_player_on_top(body)


## Pantulkan hanya jika Poci sedang jatuh dan kakinya di atas permukaan.
func _on_player_on_top(player: Player) -> void:
	if player.state in [Player.State.DEAD, Player.State.RESPAWN]:
		return
	if player.velocity.y < 0.0:
		return
	var feet_y := player.global_position.y + Player.HALF_HEIGHT
	if feet_y > global_position.y + 14.0:
		return
	player.pogo_bounce()
	_cooldown = 0.25
	_sprite.texture = _sprite_active
