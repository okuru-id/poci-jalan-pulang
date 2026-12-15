class_name BossPenjagaHutan
extends Area2D
## Boss World 2: Penjaga Hutan Bambu (7 HP, 3 jurus rotasi + Fase 2 saat HP <= 3).
## Origin node = posisi kaki. Bisa dilukai dengan injak kepala, Ghost Dash, atau Ludah Pocong.

signal boss_engaged
signal boss_defeated

enum AiState { IDLE, MOVE, WINDUP, WAVE_CAST, SLAM, SUMMON, PHASE2, STUNNED, DEAD }
enum BossMove { WAVE, JUMP_SLAM, SUMMON }

const ANIM_DIR := "res://assets/characters/bosses/penjaga_hutan_bambu/boss_penjaga_hutan_bambu_"
const SFX_DIR := "res://assets/audio/sfx/enemy/"
const GRAVITY := 1400.0
const PIT_DESPAWN_Y := 1600.0
const SPRITE_SCALE := 0.36
const MAX_HP := 7

@export var patrol_min_x := 0.0
@export var patrol_max_x := 0.0

var _dir := -1
var _vx := 0.0
var _vy := 0.0
var _hp := MAX_HP
var _ai: AiState = AiState.IDLE
var _next_move: BossMove = BossMove.WAVE
var _move_idx := 0
var _phase2 := false
var _engaged := false
var _timer := 0.0
var _cooldown := 0.9
var _invul := 0.0
var _anim_time := 0.0
var _leap_phase := 0.0
var _leap_start_x := 0.0
var _leap_target_x := 0.0
var _action_done := false
var _wave_shots_left := 0
var _wave_shot_timer := 0.0
var _base_sprite_pos := Vector2.ZERO
var _summons: Array[Genderuwo] = []

var _sprite: AnimatedSprite2D
var _aura: Sprite2D
var _hp_bg: ColorRect
var _hp_fill: ColorRect


func _ready() -> void:
	collision_layer = 4
	collision_mask = 2
	z_index = 0

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(88.0, 128.0)
	shape.shape = rect
	shape.position = Vector2(0.0, -66.0)
	add_child(shape)

	var vfx_path := ANIM_DIR + "vfx.png"
	if ResourceLoader.exists(vfx_path):
		_aura = Sprite2D.new()
		_aura.texture = load(vfx_path)
		_aura.scale = Vector2.ONE * 0.42
		_aura.position = Vector2(0.0, -68.0)
		_aura.modulate = Color(0.45, 1.0, 0.82, 0.38)
		add_child(_aura)

	var frames := FrameLoader.new_frames()
	FrameLoader.add_anim(frames, &"idle", ANIM_DIR + "idle", 8.0, true)
	FrameLoader.add_anim(frames, &"move", ANIM_DIR + "move", 9.0, true)
	FrameLoader.add_anim(frames, &"telegraph", ANIM_DIR + "telegraph", 10.0, false)
	FrameLoader.add_anim(frames, &"slam", ANIM_DIR + "attack_slam", 12.0, false)
	FrameLoader.add_anim(frames, &"wave", ANIM_DIR + "attack_wave", 12.0, false)
	FrameLoader.add_anim(frames, &"summon", ANIM_DIR + "attack_summon", 10.0, false)
	FrameLoader.add_anim(frames, &"phase2", ANIM_DIR + "phase_transition", 10.0, false)
	FrameLoader.add_anim(frames, &"hurt", ANIM_DIR + "hurt", 12.0, false)
	FrameLoader.add_anim(frames, &"death", ANIM_DIR + "defeated", 10.0, false)

	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	# Telapak akar berada di y=466 pada frame 512px -> pakai 460 agar menapak pas di rumput.
	_base_sprite_pos = Vector2(0.0, -(460.0 - 256.0) * SPRITE_SCALE)
	_sprite.position = _base_sprite_pos
	add_child(_sprite)
	_sprite.play(&"idle")

	# Bar nyawa boss di atas kepala
	var bar_w := 112.0
	_hp_bg = ColorRect.new()
	_hp_bg.color = Color(0.05, 0.08, 0.12, 0.88)
	_hp_bg.size = Vector2(bar_w, 8.0)
	_hp_bg.position = Vector2(-bar_w * 0.5, -158.0)
	add_child(_hp_bg)
	_hp_fill = ColorRect.new()
	_hp_fill.color = Color(0.32, 0.92, 0.78)
	_hp_fill.size = Vector2(bar_w - 2.0, 6.0)
	_hp_fill.position = Vector2(1.0, 1.0)
	_hp_bg.add_child(_hp_fill)

	if patrol_max_x <= patrol_min_x:
		patrol_min_x = position.x - 240.0
		patrol_max_x = position.x + 240.0


func _physics_process(delta: float) -> void:
	if _ai == AiState.DEAD:
		return

	_anim_time += delta
	_cooldown = maxf(_cooldown - delta, 0.0)
	_invul = maxf(_invul - delta, 0.0)
	if _aura != null:
		_aura.rotation += delta * (1.8 if _phase2 else 0.85)
		var sc := 0.54 if _ai in [AiState.SUMMON, AiState.PHASE2] else (0.48 if _ai in [AiState.WINDUP, AiState.WAVE_CAST] else 0.40)
		_aura.scale = _aura.scale.lerp(Vector2.ONE * sc, minf(1.0, delta * 8.0))
		_aura.modulate = Color(1.0, 0.52, 0.25, 0.55) if _phase2 else Color(0.45, 1.0, 0.82, 0.36)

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
	var sees_player := dist <= 560.0 and dy <= 180.0

	if not _engaged:
		if sees_player:
			_engaged = true
			_dir = 1 if dx >= 0.0 else -1
			AudioManager.play_sfx(SFX_DIR + "sfx_boss_roar.wav", -4.0)
			boss_engaged.emit()
			_ai = AiState.MOVE
		else:
			_play_if_not(&"idle")
			return

	match _ai:
		AiState.IDLE, AiState.MOVE:
			if not sees_player:
				_vx = move_toward(_vx, 0.0, 500.0 * delta)
				_play_if_not(&"idle")
				return
			if dist > 24.0:
				_dir = 1 if dx >= 0.0 else -1
			if _cooldown <= 0.0:
				_prune_summons()
				_vx = 0.0
				_start_next_move(dist)
				return
			var blocked := (_dir < 0 and position.x <= patrol_min_x + 2.0) or (_dir > 0 and position.x >= patrol_max_x - 2.0)
			if blocked or dist <= 90.0:
				_vx = move_toward(_vx, 0.0, 600.0 * delta)
				_play_if_not(&"idle")
			else:
				var spd := 84.0 if _phase2 else 64.0
				_vx = move_toward(_vx, _dir * spd, 420.0 * delta)
				position.x = clampf(position.x + _vx * delta, patrol_min_x, patrol_max_x)
				_play_if_not(&"move")

		AiState.WINDUP:
			_vx = move_toward(_vx, 0.0, 700.0 * delta)
			_timer -= delta
			_sprite.modulate = Color(1.3, 1.15, 0.9) if fmod(_timer * 18.0, 2.0) > 1.0 else Color.WHITE
			if _timer <= 0.0:
				_sprite.modulate = Color.WHITE
				if _next_move == BossMove.WAVE:
					_ai = AiState.WAVE_CAST
					_wave_shots_left = 2 if _phase2 else 1
					_wave_shot_timer = 0.0
					_timer = 0.72 if _phase2 else 0.48
					_sprite.play(&"wave")
				else:
					_ai = AiState.SLAM
					_timer = 0.92
					_leap_phase = 0.0
					_leap_start_x = position.x
					if player != null:
						_leap_target_x = clampf(player.global_position.x, patrol_min_x + 36.0, patrol_max_x - 36.0)
					else:
						_leap_target_x = clampf(position.x + _dir * 140.0, patrol_min_x + 36.0, patrol_max_x - 36.0)
					_action_done = false
					_sprite.play(&"slam")
					AudioManager.play_sfx(SFX_DIR + "sfx_genderuwo_grunt.wav", -3.0)

		AiState.WAVE_CAST:
			_timer -= delta
			_wave_shot_timer -= delta
			if _wave_shots_left > 0 and _wave_shot_timer <= 0.0:
				_wave_shots_left -= 1
				_wave_shot_timer = 0.30
				_spawn_wave(_dir, 355.0 if _phase2 else 300.0, 1.55, 0.98)
				AudioManager.play_sfx(SFX_DIR + "sfx_enemy_attack.wav", -3.0)
			if _timer <= 0.0:
				_cooldown = 1.15 if _phase2 else 1.55
				_ai = AiState.MOVE

		AiState.SLAM:
			_timer -= delta
			_leap_phase = minf(_leap_phase + delta / 0.45, 1.0)
			if _leap_phase < 1.0:
				position.x = lerpf(_leap_start_x, _leap_target_x, _leap_phase)
			elif not _action_done:
				_action_done = true
				AudioManager.play_sfx("res://assets/audio/sfx/player/sfx_poci_ground_slam.wav", -3.0)
				VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_ground_slam_shockwave",
						global_position + Vector2(0.0, -18.0), 1.45, 20.0)
				VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_land_dust",
						global_position + Vector2(0.0, -12.0), 1.55, 16.0)
				_spawn_wave(-1, 275.0, 0.95, 0.78)
				_spawn_wave(1, 275.0, 0.95, 0.78)
				if player != null and absf(dx) <= 145.0 and absf(player.global_position.y - global_position.y) <= 72.0 and player.is_on_floor():
					player.take_damage(global_position.x, 1)
			if _timer <= 0.0:
				_cooldown = 1.25 if _phase2 else 1.70
				_ai = AiState.STUNNED
				_timer = 0.75
				_play_if_not(&"idle")

		AiState.SUMMON:
			_timer -= delta
			if not _action_done and _timer <= 0.35:
				_action_done = true
				_spawn_guardian_minion()
			if _timer <= 0.0:
				_cooldown = 1.75 if _phase2 else 2.35
				_ai = AiState.MOVE

		AiState.PHASE2:
			_timer -= delta
			if _timer <= 0.0:
				_sprite.modulate = Color.WHITE
				_cooldown = 0.35
				_ai = AiState.MOVE

		AiState.STUNNED:
			_timer -= delta
			if _timer <= 0.0:
				_sprite.modulate = Color.WHITE
				_ai = AiState.MOVE


func _start_next_move(dist: float) -> void:
	var seq := [BossMove.WAVE, BossMove.JUMP_SLAM, BossMove.SUMMON]
	var move: BossMove = seq[_move_idx % seq.size()]
	_move_idx += 1
	if move == BossMove.SUMMON and _summons.size() >= 1:
		move = BossMove.JUMP_SLAM if dist <= 320.0 else BossMove.WAVE
	elif move == BossMove.JUMP_SLAM and dist > 360.0:
		move = BossMove.WAVE

	_next_move = move
	if move == BossMove.SUMMON:
		_ai = AiState.SUMMON
		_timer = 0.85
		_action_done = false
		_sprite.play(&"summon")
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_roar.wav", -5.0)
	else:
		_ai = AiState.WINDUP
		_timer = 0.45 if _phase2 else 0.54
		_sprite.play(&"telegraph")
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_attack_warning.wav", -4.0)
		VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_attack_warning_ring",
				global_position + Vector2(0.0, -64.0), 1.25, 18.0)


func _spawn_wave(dir: int, spd: float, life: float, sc: float) -> void:
	var parent := get_parent() as Node2D
	if parent == null:
		return
	var wave := BossWave.new()
	wave.direction = dir
	wave.speed = spd
	wave.lifetime = life
	wave.wave_scale = sc
	wave.tint = Color(1.0, 0.62, 0.30, 0.95) if _phase2 else Color(0.45, 1.0, 0.80, 0.95)
	wave.global_position = global_position + Vector2(float(dir) * 42.0, 0.0)
	parent.add_child(wave)


func _spawn_guardian_minion() -> void:
	var parent := get_parent()
	if parent == null:
		return
	var m := Genderuwo.new()
	m.variant = Genderuwo.Variant.NORMAL
	var sx := clampf(global_position.x + _dir * 72.0, patrol_min_x + 36.0, patrol_max_x - 36.0)
	m.position = Vector2(sx, global_position.y)
	m.patrol_min_x = patrol_min_x
	m.patrol_max_x = patrol_max_x
	parent.add_child(m)
	_summons.append(m)
	VfxOnce.spawn(parent as Node2D, "res://assets/effects/vfx_teleport_burst",
			Vector2(sx, global_position.y - 42.0), 0.95, 22.0)


func _prune_summons() -> void:
	_summons = _summons.filter(func(n: Genderuwo) -> bool: return is_instance_valid(n))


func _update_motion(delta: float) -> void:
	var target_offset := Vector2.ZERO
	var target_scale := Vector2.ONE * SPRITE_SCALE
	var target_rot := 0.0
	match _ai:
		AiState.MOVE:
			if absf(_vx) > 10.0:
				var freq := 7.0 if _phase2 else 5.5
				var step := absf(sin(_anim_time * freq))
				target_scale = Vector2(SPRITE_SCALE * (1.02 - step * 0.03), SPRITE_SCALE * (0.98 + step * 0.03))
				target_rot = sin(_anim_time * freq) * 0.03
		AiState.WINDUP:
			target_offset.y = 6.0
			target_scale = Vector2(SPRITE_SCALE * 1.10, SPRITE_SCALE * 0.90)
		AiState.SLAM:
			if _leap_phase < 1.0:
				var arc := sin(_leap_phase * PI)
				target_offset.y = -arc * 128.0
				target_scale = Vector2(SPRITE_SCALE * 0.92, SPRITE_SCALE * 1.09)
			else:
				target_offset.y = 6.0
				target_scale = Vector2(SPRITE_SCALE * 1.18, SPRITE_SCALE * 0.84)
		AiState.SUMMON, AiState.PHASE2:
			target_offset.y = -14.0 - sin(_anim_time * 7.0) * 4.0
		AiState.STUNNED:
			target_rot = sin(_anim_time * 16.0) * 0.06
	_sprite.position = _sprite.position.lerp(_base_sprite_pos + target_offset, minf(1.0, delta * 18.0))
	_sprite.scale = _sprite.scale.lerp(target_scale, minf(1.0, delta * 16.0))
	_sprite.rotation = lerpf(_sprite.rotation, target_rot, minf(1.0, delta * 16.0))


func _play_if_not(anim: StringName) -> void:
	if _sprite.animation != anim and _sprite.sprite_frames.has_animation(anim):
		_sprite.play(anim)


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
	var stomp_hit := player.velocity.y > 0.0 and feet_y < global_position.y - 58.0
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
	_invul = 0.28 if not grant_sukma else 0.38
	if grant_sukma:
		GameState.add_sukma(GameState.STOMP_SUKMA_GAIN)
	if _hp_bg != null and _hp_fill != null:
		_hp_fill.size.x = (_hp_bg.size.x - 2.0) * (float(maxi(_hp, 0)) / float(MAX_HP))
	if _hp <= 0:
		_defeat(grant_sukma)
		return
	if not _phase2 and _hp <= 3:
		_phase2 = true
		_ai = AiState.PHASE2
		_timer = 0.95
		_invul = 0.95
		if _hp_fill != null:
			_hp_fill.color = Color(1.0, 0.56, 0.24)
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_phase_transition.wav", -3.0)
		_sprite.modulate = Color(1.3, 0.9, 0.75)
		_sprite.play(&"phase2")
		return
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_hurt.wav", -4.0)
	_ai = AiState.STUNNED
	_timer = 0.55
	_sprite.modulate = Color(1.35, 0.8, 0.8)
	_sprite.play(&"hurt")


func _defeat(grant_sukma: bool = true) -> void:
	_ai = AiState.DEAD
	set_deferred("monitoring", false)
	if _hp_bg != null:
		_hp_bg.visible = false
	GameState.add_score(500)
	if grant_sukma:
		GameState.add_sukma(50)
	AudioManager.play_sfx(SFX_DIR + "sfx_boss_defeat.wav", -2.0)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_enemy_defeat",
			global_position + Vector2(0.0, -68.0), 1.4, 24.0)
	_sprite.position = _base_sprite_pos
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	_sprite.rotation = 0.0
	_sprite.modulate = Color.WHITE
	_sprite.play(&"death")
	boss_defeated.emit()
	await _sprite.animation_finished
	queue_free()
