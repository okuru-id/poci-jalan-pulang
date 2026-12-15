class_name ExitPortal
extends Area2D
## Portal keluar level. Origin node = posisi kaki. Terbuka otomatis dan
## mengirim sinyal reached saat Poci menyentuhnya.

signal reached

const DIR := "res://assets/interactables/exit_portal/interact_portal_"
const SPRITE_SCALE := 0.75

var _opened := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	z_index = -1

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(96.0, 150.0)
	shape.shape = rect
	shape.position = Vector2(0.0, -78.0)
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_single(frames, &"closed", DIR + "closed.png")
	FrameLoader.add_anim(frames, &"open", DIR + "open", 12.0, false)
	FrameLoader.add_anim(frames, &"active", DIR + "active", 10.0, true)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	# Kaki portal di piksel y=219 dari frame 224px (tengah 112px).
	_sprite.position = Vector2(0.0, -(219.0 - 112.0) * SPRITE_SCALE)
	add_child(_sprite)
	_sprite.play(&"closed")

	body_entered.connect(_on_body_entered)
	open_portal()


func open_portal() -> void:
	if _opened:
		return
	_opened = true
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_portal_open.wav", -6.0)
	_sprite.play(&"open")
	await _sprite.animation_finished
	_sprite.play(&"active")


func _on_body_entered(body: Node2D) -> void:
	if not body is Player:
		return
	AudioManager.play_sfx("res://assets/audio/sfx/interaction/sfx_portal_enter.wav", -4.0)
	reached.emit()
