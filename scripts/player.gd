class_name Player
extends CharacterBody2D
## Poci: hop movement, coyote time, jump buffer, variable jump, double jump,
## ghost dash, dan state machine idle/hop/jump/fall/land/dash/hurt/dead/respawn.

signal died
signal respawned

enum State { IDLE, HOP, JUMP, FALL, LAND, DASH, HURT, DEAD, RESPAWN }

const ANIM_DIR := "res://assets/characters/poci/animations/char_poci_"
const SFX_DIR := "res://assets/audio/sfx/player/"
const VFX_DIR := "res://assets/effects/vfx_"
const SPRITE_SCALE := 0.4
const HALF_HEIGHT := 36.0
const SPRITE_FEET_OFFSET := 110.0 # jarak kaki dari tengah frame 256px

@export var config: PlayerConfig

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
var _sprite: AnimatedSprite2D


func _ready() -> void:
	if config == null:
		config = load("res://resources/player_config.tres") as PlayerConfig
	add_to_group("player")
	collision_layer = 2
	collision_mask = 1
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
	_sprite.sprite_frames = _build_frames()
	_sprite.scale = Vector2.ONE * SPRITE_SCALE
	_sprite.position = Vector2(0.0, HALF_HEIGHT - SPRITE_FEET_OFFSET * SPRITE_SCALE)
	add_child(_sprite)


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


func _process(delta: float) -> void:
	_time += delta
	_sprite.flip_h = facing < 0
	if _invul_timer > 0.0 and state != State.DEAD:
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
		_handle_dash()

	_pre_move_vy = velocity.y
	move_and_slide()
	_update_state(delta)

	if global_position.y > config.kill_y:
		_fell_in_pit()


# --------------------------------------------------------------- movement ----

func _tick_timers(delta: float) -> void:
	if is_on_floor():
		_coyote_timer = config.coyote_time
		_air_jumps_left = config.max_air_jumps
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)
	_buffer_timer = maxf(_buffer_timer - delta, 0.0)
	_invul_timer = maxf(_invul_timer - delta, 0.0)
	_dash_cooldown = maxf(_dash_cooldown - delta, 0.0)


func _handle_horizontal(dir: float, delta: float) -> void:
	var on_floor := is_on_floor()
	var accel := config.acceleration if on_floor else config.acceleration * config.air_control
	if absf(dir) > 0.1:
		facing = 1 if dir > 0.0 else -1
		velocity.x = move_toward(velocity.x, dir * config.move_speed, accel * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, config.friction * delta)


func _handle_jump() -> void:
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


func _handle_dash() -> void:
	if not config.dash_enabled or _dash_cooldown > 0.0:
		return
	if Input.is_action_just_pressed("dash"):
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
	if _invul_timer > 0.0 or state in [State.DEAD, State.RESPAWN, State.DASH]:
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


func is_dashing() -> bool:
	return state == State.DASH


func _die() -> void:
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
