class_name Genderuwo
extends Area2D
## Musuh berat World 2 (Hutan Bambu). Origin node = posisi kaki.
## Bergerak lambat, menggeram lalu menerjang (charge), berhenti dengan telegraph
## sebelum menghantam tanah (area slam). Injak dari atas atau Ghost Dash untuk melukainya.

enum Variant { NORMAL, ELDER }
enum AiState { PATROL, CHARGE, WINDUP, SLAM, STUNNED, DEAD }

const ANIM_DIR := "res://assets/characters/enemies/genderuwo/enemy_genderuwo_"
const SFX_DIR := "res://assets/audio/sfx/enemy/"
const GRAVITY := 1400.0
const PIT_DESPAWN_Y := 1600.0

@export var variant: Variant = Variant.NORMAL
@export var patrol_min_x := 0.0
@export var patrol_max_x := 0.0

var _dir := 1
var _vx := 0.0
var _vy := 0.0
var _hp := 2
var _max_hp := 2
var _walk_speed := 42.0
var _charge_speed := 92.0
var _slam_radius := 108.0
var _stomp_cutoff := 44.0
var _ai: AiState = AiState.PATROL
var _timer := 0.0
var _cooldown := 0.0
var _invul := 0.0
var _anim_time := 0.0
var _step_dust_timer := 0.0
var _base_scale := 0.52
var _base_sprite_pos := Vector2.ZERO
var _slam_triggered := false
var _grunted := false

var _sprite: AnimatedSprite2D
var _hp_bg: ColorRect
var _hp_fill: ColorRect


func _ready() -> void:
	collision_layer = 4
	collision_mask = 2
	z_index = 0
	if variant == Variant.ELDER:
		_max_hp = 3
		_walk_speed = 38.0
		_charge_speed = 86.0
		_slam_radius = 128.0
		_stomp_cutoff = 52.0
	else:
		_max_hp = 2
		_walk_speed = 44.0
		_charge_speed = 96.0
		_slam_radius = 108.0
		_stomp_cutoff = 44.0
	_hp = _max_hp

	_base_scale = 0.62 if variant == Variant.ELDER else 0.52
	# Telapak kaki Genderuwo di y=235 pada frame 256px -> pakai 230 agar menapak pas di rumput.
	_base_sprite_pos = Vector2(0.0, -(230.0 - 128.0) * _base_scale)
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(68.0, 108.0) if variant == Variant.ELDER else Vector2(56.0, 90.0)
	shape.shape = rect
	shape.position = Vector2(0.0, -rect.size.y * 0.5 - 2.0)
	add_child(shape)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"idle", ANIM_DIR + "idle", 8.0, true)
	FrameLoader.add_anim(frames, &"walk", ANIM_DIR + "walk", 9.0, true)
	FrameLoader.add_anim(frames, &"charge", ANIM_DIR + "charge", 13.0, true)
	FrameLoader.add_anim(frames, &"windup", ANIM_DIR + "attack_anticipation", 10.0, false)
	FrameLoader.add_anim(frames, &"slam", ANIM_DIR + "slam_attack", 13.0, false)
	FrameLoader.add_anim(frames, &"hurt", ANIM_DIR + "hurt", 12.0, false)
	FrameLoader.add_anim(frames, &"stunned", ANIM_DIR + "stunned", 9.0, true)
	FrameLoader.add_anim(frames, &"death", ANIM_DIR + "death", 11.0, false)

	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * _base_scale
	# Kaki Genderuwo pada frame 256x256 berada di y=236 (jarak 108px dari pusat 128).
	_sprite.position = _base_sprite_pos
	_sprite.modulate = _base_tint()
	add_child(_sprite)
	_sprite.play(&"walk")

	var bar_w := 68.0 if variant == Variant.ELDER else 52.0
	var bar_y := -124.0 if variant == Variant.ELDER else -106.0
	_hp_bg = ColorRect.new()
	_hp_bg.color = Color(0.06, 0.08, 0.12, 0.85)
	_hp_bg.size = Vector2(bar_w, 7.0)
	_hp_bg.position = Vector2(-bar_w * 0.5, bar_y)
	_hp_bg.visible = variant == Variant.ELDER
	add_child(_hp_bg)
	_hp_fill = ColorRect.new()
	_hp_fill.color = Color(0.88, 0.48, 0.28) if variant == Variant.ELDER else Color(0.76, 0.56, 0.36)
	_hp_fill.size = Vector2(bar_w - 2.0, 5.0)
	_hp_fill.position = Vector2(1.0, 1.0)
	_hp_bg.add_child(_hp_fill)

	if patrol_max_x <= patrol_min_x:
		patrol_min_x = position.x - 140.0
		patrol_max_x = position.x + 140.0


func _physics_process(delta: float) -> void:
	if _ai == AiState.DEAD:
		return

	_anim_time += delta
	_cooldown = maxf(_cooldown - delta, 0.0)
	_invul = maxf(_invul - delta, 0.0)
	_step_dust_timer = maxf(_step_dust_timer - delta, 0.0)

	var ground := _check_ground(delta)
	if not ground.is_empty() and _vy >= 0.0:
		global_position.y = ground.position.y
		_vy = 0.0
		_step_ai(delta)
	else:
		_vy += GRAVITY * delta
		position.y += _vy * delta
		if global_position.y > PIT_DESPAWN_Y:
			queue_free()
			return

	_sprite.flip_h = _dir < 0
	_update_motion(delta)

	for body in get_overlapping_bodies():
		if body is Player:
			_on_player_touch(body)
			break


func _step_ai(delta: float) -> void:
	var player := _find_player()
	var dx := 9999.0
	var dy := 9999.0
	if player != null and not (player.state in [Player.State.DEAD, Player.State.RESPAWN]):
		dx = player.global_position.x - global_position.x
		dy = absf(player.global_position.y - global_position.y)
	var dist := absf(dx)
	var sees_player := dist <= 260.0 and dy <= 115.0

	match _ai:
		AiState.PATROL:
			_vx = move_toward(_vx, _dir * _walk_speed, 320.0 * delta)
			position.x += _vx * delta
			if position.x >= patrol_max_x:
				position.x = patrol_max_x
				_dir = -1
			elif position.x <= patrol_min_x:
				position.x = patrol_min_x
				_dir = 1
			_play_if_not(&"walk")
			if sees_player:
				if dist > 20.0:
					_dir = 1 if dx >= 0.0 else -1
				if not _grunted:
					_grunted = true
					AudioManager.play_sfx(SFX_DIR + "sfx_genderuwo_grunt.wav", -5.0)
				_ai = AiState.CHARGE
			else:
				_grunted = false

		AiState.CHARGE:
			if not sees_player:
				_ai = AiState.PATROL
				return
			if dist > 20.0:
				_dir = 1 if dx >= 0.0 else -1
			if dist <= _slam_radius * 0.92 and _cooldown <= 0.0:
				_vx = 0.0
				_ai = AiState.WINDUP
				_timer = 0.55
				_sprite.play(&"windup")
				AudioManager.play_sfx(SFX_DIR + "sfx_genderuwo_grunt.wav", -3.0)
				VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_attack_warning_ring",
						global_position + Vector2(0.0, -52.0), 0.95, 18.0)
				return
			var blocked_edge := (_dir < 0 and position.x <= patrol_min_x + 1.0) or (_dir > 0 and position.x >= patrol_max_x - 1.0)
			if blocked_edge or dist <= 20.0:
				_vx = move_toward(_vx, 0.0, 520.0 * delta)
				_play_if_not(&"idle")
			else:
				_vx = move_toward(_vx, _dir * _charge_speed, 460.0 * delta)
				position.x = clampf(position.x + _vx * delta, patrol_min_x, patrol_max_x)
				_play_if_not(&"charge")
				if _step_dust_timer <= 0.0 and absf(_vx) > 55.0:
					_step_dust_timer = 0.34
					VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_land_dust",
							global_position + Vector2(-_dir * 12.0, -6.0), 0.55, 16.0)

		AiState.WINDUP:
			_vx = move_toward(_vx, 0.0, 600.0 * delta)
			_timer -= delta
			_sprite.modulate = Color(1.35, 0.95, 0.78) if fmod(_timer * 18.0, 2.0) > 1.0 else _base_tint()
			if _timer <= 0.0:
				_sprite.modulate = _base_tint()
				_ai = AiState.SLAM
				_timer = 0.58
				_slam_triggered = false
				_sprite.play(&"slam")
				AudioManager.play_sfx(SFX_DIR + "sfx_enemy_attack.wav", -3.0)

		AiState.SLAM:
			_vx = 0.0
			_timer -= delta
			if not _slam_triggered and _timer <= 0.36:
				_slam_triggered = true
				AudioManager.play_sfx("res://assets/audio/sfx/player/sfx_poci_ground_slam.wav", -4.0)
				VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_ground_slam_shockwave",
						global_position + Vector2(_dir * 18.0, -14.0),
						1.25 if variant == Variant.ELDER else 0.95, 20.0)
				VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_land_dust",
						global_position + Vector2(_dir * 20.0, -12.0),
						1.45 if variant == Variant.ELDER else 1.15, 16.0)
				if variant == Variant.ELDER:
					_spawn_slam_wave(_dir)
				if player != null and absf(dx) <= _slam_radius and absf(player.global_position.y - global_position.y) <= 64.0 and player.is_on_floor():
					player.take_damage(global_position.x, 1)
			if _timer <= 0.0:
				_cooldown = 1.8
				_ai = AiState.STUNNED
				_timer = 0.65
				_sprite.play(&"stunned")

		AiState.STUNNED:
			_vx = move_toward(_vx, 0.0, 600.0 * delta)
			_timer -= delta
			if _timer <= 0.0:
				_sprite.modulate = _base_tint()
				_ai = AiState.PATROL


func _spawn_slam_wave(dir: int) -> void:
	var parent := get_parent() as Node2D
	if parent == null:
		return
	var wave := BossWave.new()
	wave.direction = dir
	wave.speed = 250.0
	wave.lifetime = 0.85
	wave.wave_scale = 0.72
	wave.tint = Color(1.0, 0.72, 0.38, 0.92)
	wave.global_position = global_position + Vector2(float(dir) * 30.0, 0.0)
	parent.add_child(wave)


func _update_motion(delta: float) -> void:
	var spd := absf(_vx)
	if _sprite.animation == &"walk" or _sprite.animation == &"charge":
		_sprite.speed_scale = clampf(spd / (_walk_speed if _sprite.animation == &"walk" else _charge_speed), 0.75, 1.30)
	else:
		_sprite.speed_scale = 1.0

	var target_offset := Vector2.ZERO
	var target_scale := Vector2.ONE * _base_scale
	var target_rot := 0.0
	match _ai:
		AiState.PATROL, AiState.CHARGE:
			# Tetap menapak berat di tanah (tidak memantul naik); cukup ayunan bobot halus.
			if spd > 8.0:
				var freq := 9.0 if _ai == AiState.CHARGE else 5.2
				var step := absf(sin(_anim_time * freq))
				target_scale = Vector2(_base_scale * (1.02 - step * 0.03), _base_scale * (0.98 + step * 0.03))
				target_rot = sin(_anim_time * freq) * (0.035 if _ai == AiState.CHARGE else 0.02)
		AiState.WINDUP:
			target_scale = Vector2(_base_scale * 0.94, _base_scale * 1.08)
			target_rot = -_dir * 0.07
		AiState.SLAM:
			if _slam_triggered:
				target_offset.y = 5.0
				target_scale = Vector2(_base_scale * 1.16, _base_scale * 0.86)
			else:
				target_offset.y = -6.0
				target_scale = Vector2(_base_scale * 0.95, _base_scale * 1.06)
		AiState.STUNNED:
			target_rot = sin(_anim_time * 16.0) * 0.06
	_sprite.position = _sprite.position.lerp(_base_sprite_pos + target_offset, minf(1.0, delta * 16.0))
	_sprite.scale = _sprite.scale.lerp(target_scale, minf(1.0, delta * 15.0))
	_sprite.rotation = lerpf(_sprite.rotation, target_rot, minf(1.0, delta * 15.0))


func _play_if_not(anim: StringName) -> void:
	if _sprite.animation != anim and _sprite.sprite_frames.has_animation(anim):
		_sprite.play(anim)


func _base_tint() -> Color:
	return Color(0.88, 0.80, 0.86) if variant == Variant.ELDER else Color.WHITE


func _find_player() -> Player:
	var players := get_tree().get_nodes_in_group("player")
	return players[0] as Player if not players.is_empty() else null


func _check_ground(delta: float) -> Dictionary:
	var space := get_world_2d().direct_space_state
	if space == null:
		return {}
	var from := global_position + Vector2(0.0, -8.0)
	var to := global_position + Vector2(0.0, maxf(10.0, _vy * delta + 10.0))
	var query := PhysicsRayQueryParameters2D.create(from, to, 1 | 8)
	query.collide_with_areas = false
	query.collide_with_bodies = true
	return space.intersect_ray(query)


func _on_player_touch(player: Player) -> void:
	if player.state in [Player.State.DEAD, Player.State.RESPAWN]:
		return
	var feet_y := player.global_position.y + Player.HALF_HEIGHT
	var stomp_hit := player.velocity.y > 0.0 and feet_y < global_position.y - _stomp_cutoff
	var movement_hit := player.is_dashing() or stomp_hit
	if movement_hit or player.is_enraged():
		if _invul > 0.0:
			return
		if stomp_hit and not player.is_dashing():
			player.bounce()
		player.play_rage_bite(global_position.x)
		_take_hit(1, movement_hit)
	else:
		player.take_damage(global_position.x)


func take_projectile_hit(amount: int = 1) -> void:
	if _ai == AiState.DEAD or _invul > 0.0:
		return
	_take_hit(amount, false)


func _take_hit(amount: int = 1, grant_sukma: bool = true) -> void:
	_hp -= amount
	_invul = 0.25 if not grant_sukma else 0.35
	if grant_sukma:
		GameState.add_sukma(GameState.STOMP_SUKMA_GAIN)
	if _hp_bg != null and _hp_fill != null:
		_hp_bg.visible = true
		_hp_fill.size.x = (_hp_bg.size.x - 2.0) * (float(maxi(_hp, 0)) / float(_max_hp))
	if _hp <= 0:
		_defeat(grant_sukma)
		return
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_hurt.wav", -4.0)
	_ai = AiState.STUNNED
	_timer = 0.55
	_sprite.modulate = Color(1.4, 0.75, 0.75)
	_sprite.play(&"hurt")


func _defeat(grant_sukma: bool = true) -> void:
	_ai = AiState.DEAD
	set_deferred("monitoring", false)
	if _hp_bg != null:
		_hp_bg.visible = false
	GameState.add_score(150 if variant == Variant.ELDER else 100)
	if grant_sukma:
		GameState.add_sukma(15)
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_defeat.wav", -3.0)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_enemy_defeat",
			global_position + Vector2(0.0, -56.0), 1.0, 24.0)
	_sprite.position = _base_sprite_pos
	_sprite.scale = Vector2.ONE * _base_scale
	_sprite.rotation = 0.0
	_sprite.speed_scale = 1.0
	_sprite.modulate = Color.WHITE
	_sprite.play(&"death")
	await _sprite.animation_finished
	queue_free()
