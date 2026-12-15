class_name Checkpoint
extends Area2D
## Lentera checkpoint. Origin node = posisi kaki. Menyimpan posisi respawn Poci.

const DIR := "res://assets/interactables/checkpoint_lantern/interact_checkpoint_"
const SPRITE_SCALE := 0.5

var activated := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	z_index = 0

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(60.0, 96.0)
	shape.shape = rect
	shape.position = Vector2(0.0, -48.0)
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_single(frames, &"inactive", DIR + "inactive.png")
	FrameLoader.add_anim(frames, &"activate", DIR + "activate", 12.0, false)
	FrameLoader.add_anim(frames, &"active", DIR + "active", 8.0, true)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	_sprite.position = Vector2(0.0, -(187.0 - 96.0) * SPRITE_SCALE) # kaki di y=187 dari frame 192px
	add_child(_sprite)
	_sprite.play(&"inactive")

	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if activated or not body is Player:
		return
	activated = true
	GameState.set_checkpoint(global_position + Vector2(0.0, -Player.HALF_HEIGHT - 4.0))
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_checkpoint_activate.wav", -4.0)
	_sprite.play(&"activate")
	await _sprite.animation_finished
	_sprite.play(&"active")
