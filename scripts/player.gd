class_name Player
extends CharacterBody2D
## Poci: hop movement, coyote time, jump buffer, variable jump, double jump,
## ghost dash, Poci Pogo, pemulihan Sukma (tahan ability di tanah),
## dan state machine idle/hop/jump/fall/land/dash/hurt/dead/respawn.

signal died
signal respawned
## Dipancarkan saat progres pemulihan Sukma berubah (0..1), untuk HUD.
signal heal_progress_changed(progress: float)
signal rage_seconds_changed(seconds: int)

enum State { IDLE, HOP, JUMP, FALL, LAND, DASH, HURT, DEAD, RESPAWN }

const ANIM_DIR := "res://assets/characters/poci/animations/char_poci_"
const SFX_DIR := "res://assets/audio/sfx/player/"
const VFX_DIR := "res://assets/effects/vfx_"
const SPRITE_SCALE := 0.4
const HALF_HEIGHT := 36.0
const SPRITE_FEET_OFFSET := 110.0 # jarak kaki dari tengah frame 256px
const ONE_WAY_LAYER := 8
const DROP_THROUGH_TIME := 0.22
const SPIT_COOLDOWN := 0.35
const RAGE_DURATION := 10.0
const RAGE_SHEET := preload("res://assets/characters/poci/animations/char_poci_rage_sheet.png")
const HENSHIN_SHEET := preload("res://assets/characters/poci/animations/char_poci_henshin_sheet.png")
const BITE_SHEET := preload("res://assets/characters/poci/animations/char_poci_rage_bite_sheet.png")

@export var config: PlayerConfig
## Jika > 0, menggantikan config.kill_y untuk level dengan area bawah yang dalam.
@export var kill_y_override := 0.0

var state: State = State.IDLE
var facing := 1
var spawn_position := Vector2.ZERO

var _coyote_timer := 0.0
var _buffer_timer := 0.0
var _air_jumps_left := 0
var _state_timer := 0.0
var _invul_timer := 0.0
var _dash_cooldown := 0.0
var _step_timer := 0.0
var _was_on_floor := true
var _pre_move_vy := 0.0
var _time := 0.0
var _trail_timer := 0.0
var _heal_timer := 0.0
var _heal_latched := false
var _heal_candidate := false
var _pogo_chain := 0
var _drop_timer := 0.0
var _spit_cooldown := 0.0
var _sprite: AnimatedSprite2D
var _action_sprite: AnimatedSprite2D
var _queued_bite_dir := 0
var _normal_frames: SpriteFrames
var _rage_frames: SpriteFrames
var _rage_remaining := 0.0


func _ready() -> void:
	if config == null:
		config = load("res://resources/player_config.tres") as PlayerConfig
	add_to_group("player")
	collision_layer = 2
	collision_mask = 1 | ONE_WAY_LAYER
	z_index = 1
	_build_body()
	spawn_position = global_position
	_set_state(State.IDLE, true)


func _build_body() -> void:
	var shape := CollisionShape2D.new()
	var capsule := CapsuleShape2D.new()
	capsule.radius = 15.0
	capsule.height = HALF_HEIGHT * 2.0
	shape.shape = capsule
	add_child(shape)

	_sprite = AnimatedSprite2D.new()
	_normal_frames = _build_frames()
	_rage_frames = _build_rage_frames()
	_sprite.sprite_frames = _normal_frames
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	_sprite.position = Vector2(0.0, HALF_HEIGHT - SPRITE_FEET_OFFSET * SPRITE_SCALE)
	add_child(_sprite)

	# Animasi gerak tetap berjalan di balik henshin dan gigitan.
	_action_sprite = AnimatedSprite2D.new()
	_action_sprite.sprite_frames = _rage_frames
	_action_sprite.position = _sprite.position
	_action_sprite.scale = _sprite.scale
	_action_sprite.hide()
	_action_sprite.animation_finished.connect(_finish_rage_action)
	add_child(_action_sprite)


func _build_frames() -> SpriteFrames:
	var f := FrameLoader.new_frames()
	FrameLoader.add_anim(f, &"idle", ANIM_DIR + "idle", 8.0, true)
	FrameLoader.add_anim(f, &"hop", ANIM_DIR + "hop", 14.0, true)
	FrameLoader.add_anim(f, &"jump", ANIM_DIR + "jump_rise", 12.0, false)
	FrameLoader.add_anim(f, &"double_jump", ANIM_DIR + "double_jump", 16.0, false)
	FrameLoader.add_anim(f, &"fall", ANIM_DIR + "fall", 10.0, true)
	FrameLoader.add_anim(f, &"land", ANIM_DIR + "land", 18.0, false)
	FrameLoader.add_anim(f, &"dash", ANIM_DIR + "ghost_dash", 18.0, true)
	FrameLoader.add_anim(f, &"hurt", ANIM_DIR + "hurt", 12.0, false)
	FrameLoader.add_anim(f, &"death", ANIM_DIR + "death", 10.0, false)
	FrameLoader.add_anim(f, &"respawn", ANIM_DIR + "respawn", 12.0, false)
	return f


func _sheet_poses(sheet: Texture2D) -> Array[AtlasTexture]:
	var poses: Array[AtlasTexture] = []
	for y in range(0, sheet.get_height(), 256):
		for x in range(0, sheet.get_width(), 256):
			var pose := AtlasTexture.new()
			pose.atlas = sheet
			pose.region = Rect2(x, y, 256, 256)
			poses.append(pose)
	return poses


func _build_rage_frames() -> SpriteFrames:
	# Baris 1: diam. Baris 2: hop. Baris 3: lompat, jatuh, dua pose dash.
	var poses := _sheet_poses(RAGE_SHEET)
	var frames := FrameLoader.new_frames()
	for clip in [
		[&"idle", 7.0, true, [0, 1, 2, 3]],
		[&"hop", 12.0, true, [4, 5, 6, 7]],
		[&"jump", 14.0, false, [5, 8]],
		[&"double_jump", 16.0, false, [6, 8]],
		[&"fall", 10.0, false, [7, 9]],
		[&"land", 18.0, false, [4, 0]],
		[&"dash", 18.0, false, [10, 11]],
	]:
		frames.add_animation(clip[0])
		frames.set_animation_speed(clip[0], clip[1])
		frames.set_animation_loop(clip[0], clip[2])
		for index in clip[3]:
			frames.add_frame(clip[0], poses[index])
	for action in [[&"henshin", HENSHIN_SHEET, 8.0], [&"bite", BITE_SHEET, 18.0]]:
		frames.add_animation(action[0])
		frames.set_animation_loop(action[0], false)
		frames.set_animation_speed(action[0], action[2])
		for pose in _sheet_poses(action[1]):
			frames.add_frame(action[0], pose)
	return frames


func is_enraged() -> bool:
	return _rage_remaining > 0.0


## Beberapa musuh bisa terkena dalam satu gigitan. Jeda hit diatur tiap musuh.
func play_rage_bite(target_x: float) -> void:
	if not is_enraged():
		return
	var offset_x := target_x - global_position.x
	var direction := facing if is_zero_approx(offset_x) else int(signf(offset_x))
	if _action_sprite.visible:
		# Musuh tetap menerima damage saat kontak. Hanya visual gigitan yang menunggu.
		if _action_sprite.animation == &"henshin":
			_queued_bite_dir = direction
		return
	_play_rage_action(&"bite", direction)


func _play_rage_action(anim: StringName, direction: int) -> void:
	_action_sprite.flip_h = direction < 0
	_sprite.hide()
	_action_sprite.show()
	_action_sprite.play(anim)
	if anim == &"bite":
		AudioManager.play_sfx("res://assets/audio/sfx/enemy/sfx_enemy_attack.wav", -6.0, 1.25)


func _finish_rage_action() -> void:
	_action_sprite.stop()
	if _queued_bite_dir != 0:
		_play_rage_action(&"bite", _queued_bite_dir)
		_queued_bite_dir = 0
		return
	_action_sprite.hide()
	_sprite.show()


func _handle_rage() -> void:
	if not Input.is_action_just_pressed("rage") or is_enraged():
		return
	if not GameState.spend_sukma(GameState.RAGE_SUKMA_COST):
		return
	_rage_remaining = RAGE_DURATION
	_switch_form(_rage_frames)
	_play_rage_action(&"henshin", facing)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_spirit_phase.wav", -1.0, 0.7)
	rage_seconds_changed.emit(ceili(RAGE_DURATION))


func _switch_form(frames: SpriteFrames) -> void:
	var anim := _sprite.animation
	_sprite.sprite_frames = frames
	_sprite.play(anim if frames.has_animation(anim) else &"idle")
	_sprite.self_modulate = Color(2.0, 1.35, 1.15)
	create_tween().tween_property(_sprite, "self_modulate", Color.WHITE, 0.18)


func _end_rage() -> void:
	_rage_remaining = 0.0
	_queued_bite_dir = 0
	_finish_rage_action()
	_switch_form(_normal_frames)
	rage_seconds_changed.emit(0)


func _process(delta: float) -> void:
	_time += delta
	_sprite.flip_h = facing < 0
	if _action_sprite.visible and _action_sprite.animation == &"henshin":
		_action_sprite.flip_h = _sprite.flip_h
	if _invul_timer > 0.0 and state != State.DEAD and not is_enraged():
		_sprite.modulate.a = 0.45 + 0.55 * absf(sin(_time * 20.0))
	else:
		_sprite.modulate.a = 1.0


func _physics_process(delta: float) -> void:
	_tick_timers(delta)

	match state:
		State.DEAD:
			_process_dead(delta)
			return
		State.RESPAWN:
			_process_respawn(delta)
			return

	_handle_rage()
	if Input.is_action_just_pressed("jump"):
		_buffer_timer = config.jump_buffer_time

	if state == State.DASH:
		_process_dash(delta)
	elif state == State.HURT:
		_process_hurt(delta)
	else:
		velocity.y = minf(velocity.y + config.gravity * delta, config.max_fall_speed)
		_handle_horizontal(Input.get_axis("move_left", "move_right"), delta)
		_handle_jump()
		_handle_ability(delta)
		_handle_spit()

	_pre_move_vy = velocity.y
	move_and_slide()
	_update_state(delta)

	var active_kill_y := kill_y_override if kill_y_override > 0.0 else config.kill_y
	if global_position.y > active_kill_y:
		_fell_in_pit()


# --------------------------------------------------------------- movement ----

func _tick_timers(delta: float) -> void:
	if is_enraged():
		var previous_seconds := ceili(_rage_remaining)
		_rage_remaining -= delta
		if _rage_remaining <= 0.00001:
			_end_rage()
		elif ceili(_rage_remaining) != previous_seconds:
			rage_seconds_changed.emit(ceili(_rage_remaining))
	if is_on_floor():
		_coyote_timer = config.coyote_time
		_air_jumps_left = config.max_air_jumps
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)
	_buffer_timer = maxf(_buffer_timer - delta, 0.0)
	_invul_timer = maxf(_invul_timer - delta, 0.0)
	_dash_cooldown = maxf(_dash_cooldown - delta, 0.0)
	_spit_cooldown = maxf(_spit_cooldown - delta, 0.0)
	if _drop_timer > 0.0:
		_drop_timer = maxf(_drop_timer - delta, 0.0)
		if _drop_timer == 0.0:
			collision_mask = 1 | ONE_WAY_LAYER


func _handle_horizontal(dir: float, delta: float) -> void:
	var on_floor := is_on_floor()
	var accel := config.acceleration if on_floor else config.acceleration * config.air_control
	if absf(dir) > 0.1:
		facing = 1 if dir > 0.0 else -1
		velocity.x = move_toward(velocity.x, dir * config.move_speed, accel * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, config.friction * delta)


func _handle_jump() -> void:
	# Tahan S/Bawah + Lompat di platform one-way untuk turun ke bawah (ala Hollow Knight).
	if _buffer_timer > 0.0 and is_on_floor() and Input.is_action_pressed("move_down") and _is_standing_on_one_way():
		_drop_timer = DROP_THROUGH_TIME
		collision_mask = 1
		position.y += 2.0
		velocity.y = maxf(velocity.y, 120.0)
		_buffer_timer = 0.0
		_coyote_timer = 0.0
		_set_state(State.FALL, true)
		return

	if _buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = config.jump_velocity
		_buffer_timer = 0.0
		_coyote_timer = 0.0
		_set_state(State.JUMP, true)
		AudioManager.play_sfx(SFX_DIR + "sfx_poci_jump_0%d.wav" % randi_range(1, 3), -4.0)
		_dust(&"jump_dust", 0.8)
	elif Input.is_action_just_pressed("jump") and _air_jumps_left > 0 and not is_on_floor():
		_air_jumps_left -= 1
		velocity.y = config.double_jump_velocity
		_buffer_timer = 0.0
		_set_state(State.JUMP, true)
		_sprite.play(&"double_jump")
		AudioManager.play_sfx(SFX_DIR + "sfx_poci_double_jump.wav", -4.0)
		_spawn_vfx(&"double_jump_ring", Vector2.ZERO, 0.7, false, 20.0)

	# Variable jump: lepas tombol lebih awal = lompatan lebih pendek.
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= config.jump_cut_multiplier


func _is_standing_on_one_way() -> bool:
	var on_one_way := false
	for i in get_slide_collision_count():
		var col := get_slide_collision(i)
		if col.get_normal().y >= -0.5:
			continue
		var collider := col.get_collider() as CollisionObject2D
		if collider == null:
			continue
		if (collider.collision_layer & 1) != 0:
			return false
		if (collider.collision_layer & ONE_WAY_LAYER) != 0:
			on_one_way = true
	return on_one_way


func _handle_ability(delta: float) -> void:
	# Tombol ability punya dua arti di tanah: ketuk = Lesat Sukma (dash),
	# tahan = pemulihan Sukma (1 hati, biaya 33). Saat heal memungkinkan,
	# tekanan ditahan dulu: lepas sebelum ambang = dash, bertahan sampai
	# ambang = heal lalu latch sampai tombol dilepas (desain Phase 2).
	var pressed := Input.is_action_pressed("dash")
	if not pressed:
		if _heal_candidate and not _heal_latched and _heal_timer < config.heal_hold_time:
			_try_dash()
		_heal_candidate = false
		_heal_latched = false
		if _heal_timer > 0.0:
			_heal_timer = 0.0
			heal_progress_changed.emit(0.0)
		return
	if _heal_latched:
		return
	if Input.is_action_just_pressed("dash"):
		_heal_candidate = _can_heal_hold()
		if not _heal_candidate:
			_try_dash()
			return
	if not _heal_candidate:
		return
	if not is_on_floor() or GameState.health >= GameState.max_health \
			or GameState.sukma < GameState.HEAL_SUKMA_COST:
		_heal_candidate = false
		if _heal_timer > 0.0:
			_heal_timer = 0.0
			heal_progress_changed.emit(0.0)
		return
	_heal_timer += delta
	heal_progress_changed.emit(clampf(_heal_timer / config.heal_hold_time, 0.0, 1.0))
	if _heal_timer >= config.heal_hold_time:
		_heal_latched = true
		_heal_candidate = false
		_heal_timer = 0.0
		heal_progress_changed.emit(0.0)
		if GameState.spend_sukma(GameState.HEAL_SUKMA_COST):
			GameState.heal(1)
			AudioManager.play_sfx("res://assets/audio/sfx/collectible/sfx_heart_collect_01.wav", -4.0)
			_spawn_vfx(&"collect_sparkle", Vector2(0.0, -40.0), 0.7, false, 22.0)


func _handle_spit() -> void:
	if not Input.is_action_just_pressed("spit") or _spit_cooldown > 0.0:
		return
	if not GameState.spend_sukma(GameState.SPIT_SUKMA_COST):
		return
	var parent := get_parent() as Node2D
	if parent == null:
		return
	_spit_cooldown = SPIT_COOLDOWN
	var spit := PociSpit.new()
	spit.direction = facing
	spit.global_position = global_position + Vector2(float(facing) * 20.0, -12.0)
	parent.add_child(spit)
	# Sedikit hentakan mundur & squash-pop ekspresif saat menyemburkan Ludah Pocong.
	velocity.x -= float(facing) * 42.0
	_sprite.scale = Vector2(SPRITE_SCALE * 1.18, SPRITE_SCALE * 0.86)
	var tw := create_tween()
	tw.tween_property(_sprite, "scale", Vector2.ONE * SPRITE_SCALE, 0.14)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_spirit_phase.wav", -3.0, randf_range(1.15, 1.35))
	_spawn_vfx(&"poci_spit_cast", Vector2(float(facing) * 22.0, -12.0), 0.42, facing < 0, 24.0)


## True bila tekanan ability saat ini boleh dipakai untuk heal:
## di tanah, hati kurang, dan Sukma cukup.
func _can_heal_hold() -> bool:
	return is_on_floor() and GameState.health < GameState.max_health and GameState.sukma >= GameState.HEAL_SUKMA_COST


func _try_dash() -> void:
	if not config.dash_enabled or _dash_cooldown > 0.0 or _heal_latched:
		return
	_dash_cooldown = config.dash_cooldown
	_state_timer = config.dash_time
	_trail_timer = 0.0
	_set_state(State.DASH)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_dash.wav", -4.0)
	_spawn_vfx(&"ghost_dash_trail", Vector2.ZERO, 0.8, facing < 0, 30.0)


func _process_dash(delta: float) -> void:
	_state_timer -= delta
	_trail_timer -= delta
	velocity.y = 0.0
	velocity.x = facing * config.dash_speed
	if _trail_timer <= 0.0:
		_trail_timer = 0.06
		_spawn_vfx(&"ghost_dash_trail", Vector2.ZERO, 0.8, facing < 0, 30.0)
	if _state_timer <= 0.0:
		velocity.x = facing * config.move_speed * 0.5
		_set_state(State.FALL)


func _process_hurt(delta: float) -> void:
	_state_timer -= delta
	velocity.y = minf(velocity.y + config.gravity * delta, config.max_fall_speed)
	velocity.x = move_toward(velocity.x, 0.0, config.friction * 0.3 * delta)
	if _state_timer <= 0.0:
		_set_state(State.IDLE)


func _update_state(delta: float) -> void:
	var on_floor := is_on_floor()

	if state == State.DASH or state == State.HURT:
		_was_on_floor = on_floor
		return

	if on_floor:
		_pogo_chain = 0
		if not _was_on_floor:
			if _pre_move_vy >= config.hard_land_speed:
				AudioManager.play_sfx(SFX_DIR + "sfx_poci_land_hard.wav", -6.0)
				_dust(&"land_dust", 1.0)
				_state_timer = config.land_time
				_set_state(State.LAND)
			else:
				AudioManager.play_sfx(SFX_DIR + "sfx_poci_land_soft.wav", -10.0)
				_dust(&"hop_dust", 0.7)
		if state == State.LAND:
			_state_timer -= delta
			if _state_timer <= 0.0:
				_set_state(State.IDLE)
		if state != State.LAND:
			if absf(velocity.x) > 12.0:
				_set_state(State.HOP)
				_step_timer -= delta
				if _step_timer <= 0.0:
					_step_timer = 0.32
					AudioManager.play_sfx(SFX_DIR + "sfx_poci_hop_0%d.wav" % randi_range(1, 3), -12.0)
					_dust(&"hop_dust", 0.55)
			else:
				_set_state(State.IDLE)
	else:
		if velocity.y > 0.0 and state != State.FALL:
			_set_state(State.FALL)
		elif velocity.y < 0.0 and state != State.JUMP:
			_set_state(State.JUMP)

	_was_on_floor = on_floor


# ------------------------------------------------------------ damage/death ----

func take_damage(from_x: float, amount: int = 1) -> void:
	if is_enraged() or _invul_timer > 0.0 or state in [State.DEAD, State.RESPAWN, State.DASH]:
		return
	var alive := GameState.damage(amount)
	_invul_timer = config.invulnerability_time
	if alive:
		var dir := signf(global_position.x - from_x)
		if dir == 0.0:
			dir = -float(facing)
		velocity = Vector2(dir * config.knockback.x, config.knockback.y)
		_state_timer = config.hurt_time
		_set_state(State.HURT)
		AudioManager.play_sfx(SFX_DIR + "sfx_poci_hurt.wav", -2.0)
	else:
		_die()


## Dipanggil musuh saat Poci menginjaknya dari atas.
func bounce() -> void:
	velocity.y = config.stomp_bounce
	_air_jumps_left = config.max_air_jumps
	_set_state(State.JUMP, true)


## Pantulan Poci Pogo dari target aman (platform pantul). Menahan tombol
## lompat memperkuat pantulan, dan pantulan bisa dirangkai berturut-turut.
func pogo_bounce() -> float:
	_pogo_chain += 1
	var held := Input.is_action_pressed("jump")
	var strength := config.pogo_strong_velocity if held else config.pogo_bounce_velocity
	velocity.y = strength
	_air_jumps_left = config.max_air_jumps
	_set_state(State.JUMP, true)
	# Tubuh memipih sesaat lalu meregang mengikuti arah pantulan.
	_sprite.scale = Vector2(SPRITE_SCALE * 1.25, SPRITE_SCALE * 0.7)
	var tween := create_tween()
	tween.tween_property(_sprite, "scale", Vector2.ONE * SPRITE_SCALE, 0.18)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_charged_jump.wav", -6.0)
	_dust(&"jump_dust", 0.8)
	return strength


func is_dashing() -> bool:
	return state == State.DASH


func _die() -> void:
	if is_enraged():
		_end_rage()
	velocity = Vector2.ZERO
	_state_timer = config.dead_time
	_set_state(State.DEAD)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_death.wav", -2.0)
	died.emit()


func _process_dead(delta: float) -> void:
	_state_timer -= delta
	if _state_timer <= 0.0:
		_respawn()


func _respawn() -> void:
	GameState.restore_health()
	global_position = GameState.get_respawn_position(spawn_position)
	velocity = Vector2.ZERO
	_invul_timer = config.respawn_invulnerability
	_state_timer = config.respawn_time
	_set_state(State.RESPAWN)
	AudioManager.play_sfx(SFX_DIR + "sfx_poci_respawn.wav", -4.0)
	respawned.emit()


func _process_respawn(delta: float) -> void:
	_state_timer -= delta
	if _state_timer <= 0.0:
		_set_state(State.IDLE)


func _fell_in_pit() -> void:
	if state == State.DEAD or state == State.RESPAWN:
		return
	var alive := GameState.damage(1)
	global_position = GameState.get_respawn_position(spawn_position)
	velocity = Vector2.ZERO
	if alive:
		_invul_timer = config.invulnerability_time
		_set_state(State.IDLE)
		AudioManager.play_sfx(SFX_DIR + "sfx_poci_hurt.wav", -2.0)
	else:
		_die()


# ------------------------------------------------------------------- vfx ----

## Spawn efek satu kali di world (bukan ikut bergerak bersama Poci).
func _spawn_vfx(anim_name: StringName, world_offset: Vector2, anim_scale: float, \
		flip: bool = false, fps: float = 24.0) -> void:
	var parent := get_parent() as Node2D
	if parent == null:
		return
	VfxOnce.spawn(parent, VFX_DIR + String(anim_name), global_position + world_offset, anim_scale, fps, flip)


## Efek debu yang menempel di kaki.
func _dust(anim_name: StringName, anim_scale: float) -> void:
	_spawn_vfx(anim_name, Vector2(0.0, HALF_HEIGHT - 32.0 * anim_scale), anim_scale)


# ------------------------------------------------------------------ state ----

func _set_state(new_state: State, force: bool = false) -> void:
	if new_state == state and not force:
		return
	state = new_state
	match state:
		State.IDLE: _sprite.play(&"idle")
		State.HOP: _sprite.play(&"hop")
		State.JUMP: _sprite.play(&"jump")
		State.FALL: _sprite.play(&"fall")
		State.LAND: _sprite.play(&"land")
		State.DASH: _sprite.play(&"dash")
		State.HURT: _sprite.play(&"hurt")
		State.DEAD: _sprite.play(&"death")
		State.RESPAWN: _sprite.play(&"respawn")
