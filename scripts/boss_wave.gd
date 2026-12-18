class_name BossWave
extends Area2D
## Gelombang kejut dan dorongan Raja Tuyul.

var direction := 1
var speed := 320.0
var lifetime := 1.4
var damage := 1
var push_velocity := Vector2.ZERO
var tint := Color(1.0, 0.86, 0.35, 0.95)
var wave_scale := 0.85

var _age := 0.0
var _hit := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 | 2 # layer 1 = dinding solid, layer 2 = Poci
	z_index = 2

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(26.0 * wave_scale, 56.0 * wave_scale)
	shape.shape = rect
	shape.position = Vector2(0.0, -30.0 * wave_scale)
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"wave", "res://assets/effects/vfx_boss_energy_wave", 16.0, true)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * wave_scale
	_sprite.position = Vector2(0.0, -34.0 * wave_scale)
	_sprite.flip_h = direction < 0
	_sprite.modulate = tint
	add_child(_sprite)
	_sprite.play(&"wave")

	body_entered.connect(_on_body_entered)


func _physics_process(delta: float) -> void:
	if _hit:
		return
	_age += delta
	if _age >= lifetime:
		queue_free()
		return
	global_position.x += float(direction) * speed * delta
	# Redup perlahan menjelang akhir jangkauan.
	if _age > lifetime * 0.75:
		_sprite.modulate.a = lerpf(0.95, 0.0, (_age - lifetime * 0.75) / (lifetime * 0.25))


func _on_body_entered(body: Node2D) -> void:
	if _hit:
		return
	if body is Player:
		var player := body as Player
		if not (player.state in [Player.State.DEAD, Player.State.RESPAWN]) and not player.is_dashing():
			_hit = true
			if push_velocity != Vector2.ZERO:
				player.take_push(Vector2(direction * push_velocity.x, push_velocity.y))
			else:
				player.take_damage(global_position.x, damage)
			_burst()
	elif body is StaticBody2D or body is TileMapLayer:
		_hit = true
		_burst()


func _burst() -> void:
	set_deferred("monitoring", false)
	var parent := get_parent() as Node2D
	if parent != null:
		VfxOnce.spawn(parent, "res://assets/effects/vfx_hit_spark", global_position + Vector2(0.0, -28.0), 0.7, 24.0)
	queue_free()
