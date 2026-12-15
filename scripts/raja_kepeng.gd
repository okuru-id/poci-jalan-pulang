extends Area2D
## Uang kepeng Raja Tuyul. Lintasannya tetap setelah dilempar.

const PARTICLES := preload("res://assets/characters/bosses/raja_tuyul/boss_raja_tuyul_attack_particles.png")
const GRAVITY := 230.0
const LIFETIME := 2.0

var _velocity := Vector2.ZERO
var _age := 0.0
var _coin: Sprite2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 | 2
	z_index = 2
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 11.0
	shape.shape = circle
	add_child(shape)

	# Sel pertama atlas berisi kepeng emas berlubang persegi.
	_coin = Sprite2D.new()
	_coin.texture = PARTICLES
	_coin.region_enabled = true
	_coin.region_rect = Rect2(4, 4, 128, 128)
	_coin.scale = Vector2.ONE * 0.32
	add_child(_coin)
	body_entered.connect(_on_body_entered)


func launch(target: Vector2, direction: int, speed: float) -> void:
	var offset := target - global_position
	# Tetap arahkan ke depan jika Poci sudah berada di dalam jangkauan tangan.
	offset.x = direction * maxf(direction * offset.x, 16.0)
	var flight_time := clampf(offset.length() / speed, 0.15, 1.5)
	_velocity = offset / flight_time
	_velocity.y -= GRAVITY * flight_time * 0.5
	rotation = _velocity.angle()


func _physics_process(delta: float) -> void:
	_age += delta
	if _age >= LIFETIME:
		queue_free()
		return
	global_position += _velocity * delta + Vector2.DOWN * (0.5 * GRAVITY * delta * delta)
	_velocity.y += GRAVITY * delta
	rotation = _velocity.angle()
	_coin.rotation += signf(_velocity.x) * 9.0 * delta


func _draw() -> void:
	# Ekor cahaya menandai arah terbang, terpisah dari putaran uang.
	draw_colored_polygon(PackedVector2Array([
		Vector2(-46, 0), Vector2(-5, -7), Vector2(-5, 7)
	]), Color(1.0, 0.53, 0.08, 0.55))
	draw_line(Vector2(-28, 0), Vector2(-8, 0), Color(1.0, 0.91, 0.48), 2.0, true)


func _on_body_entered(body: Node2D) -> void:
	if is_queued_for_deletion():
		return
	if body is Player:
		if body.is_dashing() or body.state in [Player.State.DEAD, Player.State.RESPAWN]:
			return
		body.take_damage(global_position.x, 1)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_hit_spark",
			global_position, 0.45, 24.0)
	queue_free()
