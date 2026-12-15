class_name PociSpit
extends Area2D
## Proyektil Ludah Pocong: semburan ektoplasma hijau-jade yang melengkung lembut,
## melukai musuh dari jarak jauh tanpa memulihkan Sukma.

const SPEED := 520.0
const GRAVITY := 210.0
const LIFETIME := 1.25
const VFX_PREFIX := "res://assets/effects/vfx_poci_spit_"

var direction := 1
var damage := 1

var _velocity := Vector2.ZERO
var _age := 0.0
var _spent := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 | 4 # layer 1 = tanah solid, layer 4 = musuh
	z_index = 2

	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 14.0
	shape.shape = circle
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"fly", VFX_PREFIX + "fly", 24.0, true)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	# Kepala ludah di (94, 64) pada frame 128 px menjadi pusat rotasi dan kolisi.
	_sprite.offset = Vector2(-30.0, 0.0)
	_sprite.scale = Vector2.ONE * 0.7
	add_child(_sprite)
	_sprite.play(&"fly")

	_velocity = Vector2(float(direction) * SPEED, -45.0)
	_sprite.rotation = _velocity.angle()

	area_entered.connect(_on_area_entered)
	body_entered.connect(_on_body_entered)


func _physics_process(delta: float) -> void:
	if _spent:
		return
	_age += delta
	if _age >= LIFETIME:
		queue_free()
		return

	_velocity.y += GRAVITY * delta
	global_position += _velocity * delta
	_sprite.rotation = _velocity.angle()


func _on_area_entered(area: Area2D) -> void:
	if _spent:
		return
	if area.has_method("take_projectile_hit"):
		_spent = true
		area.call("take_projectile_hit", damage)
		_impact()


func _on_body_entered(body: Node2D) -> void:
	if _spent:
		return
	if body is StaticBody2D or body is TileMapLayer:
		_spent = true
		_impact()


func _impact() -> void:
	set_deferred("monitoring", false)
	var parent := get_parent() as Node2D
	if parent != null:
		VfxOnce.spawn(parent, VFX_PREFIX + "impact", global_position, 0.65, 30.0)
	queue_free()
