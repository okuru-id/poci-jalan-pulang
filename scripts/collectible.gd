class_name Collectible
extends Area2D
## Spirit energy (+skor), healing heart (+1 nyawa), golden soul (+100 skor).

enum Kind { SPIRIT, HEART, SOUL }

const PREFIX := {
	Kind.SPIRIT: "res://assets/collectibles/collectible_spirit",
	Kind.HEART: "res://assets/collectibles/collectible_heart",
	Kind.SOUL: "res://assets/collectibles/collectible_golden_soul",
}
const SFX := {
	Kind.SPIRIT: "res://assets/audio/sfx/collectible/sfx_spirit_collect_01.wav",
	Kind.HEART: "res://assets/audio/sfx/collectible/sfx_heart_collect_01.wav",
	Kind.SOUL: "res://assets/audio/sfx/collectible/sfx_spirit_large_collect.wav",
}
const SPRITE_SCALE := 0.75

@export var kind: Kind = Kind.SPIRIT

var _taken := false
var _sprite: AnimatedSprite2D


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2

	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 22.0
	shape.shape = circle
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"idle", PREFIX[kind], 10.0, true)
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	add_child(_sprite)
	_sprite.play(&"idle")
	_sprite.frame = randi() % maxi(frames.get_frame_count(&"idle"), 1)

	# Melayang pelan.
	var tween := create_tween().set_loops()
	tween.tween_property(_sprite, "position:y", -5.0, 0.8).set_trans(Tween.TRANS_SINE)
	tween.tween_property(_sprite, "position:y", 5.0, 0.8).set_trans(Tween.TRANS_SINE)

	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if _taken or not body is Player:
		return
	_taken = true
	match kind:
		Kind.SPIRIT:
			GameState.add_spirit(1)
		Kind.HEART:
			if GameState.health < GameState.max_health:
				GameState.heal(1)
			else:
				GameState.add_score(25)
		Kind.SOUL:
			GameState.add_score(100)
	AudioManager.play_sfx(SFX[kind], -6.0)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_collect_sparkle", \
			global_position, 0.6, 22.0)
	set_deferred("monitoring", false)
	var tween := create_tween().set_parallel(true)
	tween.tween_property(_sprite, "scale", Vector2.ONE * SPRITE_SCALE * 1.6, 0.2)
	tween.tween_property(_sprite, "modulate:a", 0.0, 0.2)
	tween.chain().tween_callback(queue_free)
