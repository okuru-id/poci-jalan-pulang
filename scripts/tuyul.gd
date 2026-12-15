class_name Tuyul
extends Area2D
## Musuh patrol sederhana. Origin node = posisi kaki. Injak dari atas atau
## tabrak dengan Ghost Dash untuk mengalahkannya; sentuhan lain melukai Poci.

const ANIM_DIR := "res://assets/characters/enemies/tuyul/enemy_tuyul_"
const SFX_DIR := "res://assets/audio/sfx/enemy/"
const SPRITE_SCALE := 0.6

@export var patrol_min_x := 0.0
@export var patrol_max_x := 0.0
@export var speed := 60.0

var _dir := 1
var _dead := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 4
	collision_mask = 2
	z_index = 0

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(34.0, 52.0)
	shape.shape = rect
	shape.position = Vector2(0.0, -28.0)
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"walk", ANIM_DIR + "walk", 10.0, true)
	FrameLoader.add_anim(frames, &"death", ANIM_DIR + "death", 14.0, false)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	_sprite.position = Vector2(0.0, -(122.0 - 64.0) * SPRITE_SCALE) # kaki di y=122 dari frame 128px
	add_child(_sprite)
	_sprite.play(&"walk")

	if patrol_max_x <= patrol_min_x:
		patrol_min_x = position.x - 120.0
		patrol_max_x = position.x + 120.0


func _physics_process(delta: float) -> void:
	if _dead:
		return
	position.x += _dir * speed * delta
	if position.x >= patrol_max_x:
		position.x = patrol_max_x
		_dir = -1
	elif position.x <= patrol_min_x:
		position.x = patrol_min_x
		_dir = 1
	_sprite.flip_h = _dir < 0

	for body in get_overlapping_bodies():
		if body is Player:
			_on_player_touch(body)
			break


func _on_player_touch(player: Player) -> void:
	if player.state in [Player.State.DEAD, Player.State.RESPAWN]:
		return
	var feet_y := player.global_position.y + Player.HALF_HEIGHT
	if player.is_dashing() or (player.velocity.y > 0.0 and feet_y < global_position.y - 26.0):
		if not player.is_dashing():
			player.bounce()
		_defeat()
	else:
		player.take_damage(global_position.x)


func _defeat() -> void:
	_dead = true
	set_deferred("monitoring", false)
	GameState.add_score(50)
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_defeat.wav", -4.0)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_enemy_defeat", \
			global_position + Vector2(0.0, -40.0), 0.7, 24.0)
	_sprite.play(&"death")
	await _sprite.animation_finished
	queue_free()
