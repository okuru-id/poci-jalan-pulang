class_name Tuyul
extends Area2D
## Musuh Tuyul dengan seluruh variasi World 1 (origin node = posisi kaki):
## - PATROL  : jalan santai, alert lalu mengejar singkat (1 HP).
## - THIEF   : lari lincah, mencuri Spirit Energy saat menyentuh Poci & mengembalikannya saat kalah (1 HP).
## - STRIKER : punya telegraph attack_anticipation -> serangan menerjang, lebih tangguh (2 HP).
## - RAJA    : Raja Tuyul melempar kepeng, mendorong Poci, menghantam tanah, dan memanggil Tuyul.

signal raja_defeated

enum Variant { PATROL, THIEF, STRIKER, RAJA }
enum AiState { PATROL, CHASE, WINDUP, ATTACK, THROW, SUMMON, PHASE2, STUNNED, DEAD, PUSH }
enum RajaMove { KEPENG, JUMP_SLAM, SUMMON }

const Kepeng := preload("res://scripts/raja_kepeng.gd")
const RAJA_HP := 18
const RAJA_HP_SEGMENT_WIDTH := 10.0
const RAJA_BAR_Y := -148.0
const RAJA_PUSH_RANGE := 124.0
const RAJA_PUSH_VELOCITY := Vector2(460.0, -180.0)
const ANIM_DIR := "res://assets/characters/enemies/tuyul/enemy_tuyul_"
const RAJA_DIR := "res://assets/characters/bosses/raja_tuyul/boss_raja_tuyul_"
const SFX_DIR := "res://assets/audio/sfx/enemy/"
const GRAVITY := 1400.0

@export var pit_despawn_y := 1600.0
@export var variant: Variant = Variant.PATROL
@export var patrol_min_x := 0.0
@export var patrol_max_x := 0.0
@export var speed := 60.0

var _dir := 1
var _vx := 0.0
var _vy := 0.0
var _hp := 1
var _max_hp := 1
var _ai: AiState = AiState.PATROL
var _timer := 0.0
var _cooldown := 0.0
var _invul := 0.0
var _stolen_spirit := 0
var _alerted := false
var _attack_hit_done := false
var _anim_time := 0.0
var _base_sprite_pos := Vector2.ZERO
var _base_sprite_scale := 0.60
var _leap_phase := 0.0
var _leap_start_x := 0.0
var _leap_target_x := 0.0
var _raja_move_idx := 0
var _raja_phase2 := false
var _throws_left := 0
var _kepeng_target := Vector2.ZERO
var _summons: Array[Tuyul] = []

var _sprite: AnimatedSprite2D
var _aura: Sprite2D
var _alert_icon: Sprite2D
var _hp_bg: ColorRect
var _hp_fill: ColorRect
var _stomp_cutoff := 26.0
var _detect_range := 210.0


func _ready() -> void:
	collision_layer = 4
	collision_mask = 2
	z_index = 0
	_configure_variant()
	_build_visuals()
	if patrol_max_x <= patrol_min_x:
		patrol_min_x = position.x - 120.0
		patrol_max_x = position.x + 120.0


func _configure_variant() -> void:
	match variant:
		Variant.PATROL:
			_max_hp = 1
			speed = 62.0
			_detect_range = 190.0
			_stomp_cutoff = 26.0
		Variant.THIEF:
			_max_hp = 1
			speed = 115.0
			_detect_range = 240.0
			_stomp_cutoff = 26.0
		Variant.STRIKER:
			_max_hp = 2
			speed = 70.0
			_detect_range = 220.0
			_stomp_cutoff = 30.0
		Variant.RAJA:
			_max_hp = RAJA_HP
			speed = 62.0
			_detect_range = 520.0
			_stomp_cutoff = 52.0
	_hp = _max_hp


func _build_visuals() -> void:
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	if variant == Variant.RAJA:
		rect.size = Vector2(74.0, 108.0)
		shape.position = Vector2(0.0, -56.0)
	elif variant == Variant.STRIKER:
		rect.size = Vector2(40.0, 60.0)
		shape.position = Vector2(0.0, -32.0)
	else:
		rect.size = Vector2(34.0, 52.0)
		shape.position = Vector2(0.0, -28.0)
	shape.shape = rect
	add_child(shape)

	if variant == Variant.RAJA:
		var aura_path := RAJA_DIR + "aura.png"
		if ResourceLoader.exists(aura_path):
			_aura = Sprite2D.new()
			_aura.texture = load(aura_path)
			_aura.scale = Vector2.ONE * 0.34
			_aura.position = Vector2(0.0, -56.0)
			_aura.modulate = Color(1.0, 0.9, 0.55, 0.45)
			add_child(_aura)

	var frames := _build_frames()
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = frames
	match variant:
		Variant.PATROL:
			_base_sprite_scale = 0.60
			_base_sprite_pos = Vector2(0.0, -(122.0 - 64.0) * 0.60)
		Variant.THIEF:
			_base_sprite_scale = 0.58
			_base_sprite_pos = Vector2(0.0, -(122.0 - 64.0) * 0.58)
			_sprite.modulate = Color(1.0, 0.97, 0.72) # aksen keemasan pencuri spirit
		Variant.STRIKER:
			_base_sprite_scale = 0.72
			_base_sprite_pos = Vector2(0.0, -(122.0 - 64.0) * 0.72)
			_sprite.modulate = Color(0.78, 0.92, 1.0) # aksen biru agresif
		Variant.RAJA:
			_base_sprite_scale = 0.32
			_sprite.frame_changed.connect(_on_raja_frame_changed)
			# Telapak kaki Raja Tuyul berada di y=463 pada frame 512px -> -64 px agar menapak pas di rumput.
			_base_sprite_pos = Vector2(0.0, -(456.0 - 256.0) * 0.32)
	_sprite.scale = Vector2.ONE * _base_sprite_scale
	_sprite.position = _base_sprite_pos
	add_child(_sprite)
	_sprite.play(&"walk")

	# Ikon alert kecil di atas kepala Tuyul (muncul sebentar saat mendeteksi Poci).
	var alert_path := ANIM_DIR + "alert.png"
	if variant != Variant.RAJA and ResourceLoader.exists(alert_path):
		_alert_icon = Sprite2D.new()
		_alert_icon.texture = load(alert_path)
		_alert_icon.scale = Vector2.ONE * 0.30
		_alert_icon.position = Vector2(0.0, -82.0 if variant == Variant.STRIKER else -72.0)
		_alert_icon.visible = false
		add_child(_alert_icon)

	# Satu ruas emas untuk tiap HP Raja Tuyul.
	if _max_hp > 1:
		var bar_w := RAJA_HP_SEGMENT_WIDTH * _max_hp + 2.0 if variant == Variant.RAJA else 42.0
		var bar_h := 12.0 if variant == Variant.RAJA else 7.0
		var bar_y := RAJA_BAR_Y if variant == Variant.RAJA else -78.0
		_hp_bg = ColorRect.new()
		_hp_bg.color = Color(0.06, 0.08, 0.12, 0.85)
		_hp_bg.size = Vector2(bar_w, bar_h)
		_hp_bg.position = Vector2(-bar_w * 0.5, bar_y)
		_hp_bg.visible = variant == Variant.RAJA
		_hp_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_hp_bg)
		_hp_fill = ColorRect.new()
		_hp_fill.color = Color(0.95, 0.78, 0.25) if variant == Variant.RAJA else Color(0.35, 0.85, 0.95)
		_hp_fill.size = _hp_bg.size - Vector2(2.0, 2.0)
		_hp_fill.position = Vector2(1.0, 1.0)
		_hp_fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_hp_bg.add_child(_hp_fill)
		if variant == Variant.RAJA:
			_hp_bg.z_index = 3
			for i in range(1, _max_hp):
				var divider := ColorRect.new()
				divider.color = _hp_bg.color
				divider.size = Vector2(2.0, bar_h)
				divider.position.x = i * RAJA_HP_SEGMENT_WIDTH
				divider.mouse_filter = Control.MOUSE_FILTER_IGNORE
				_hp_bg.add_child(divider)


func _build_frames() -> SpriteFrames:
	var frames := FrameLoader.new_frames()
	if variant == Variant.RAJA:
		FrameLoader.add_anim(frames, &"idle", RAJA_DIR + "idle", 9.0, true)
		FrameLoader.add_anim(frames, &"walk", RAJA_DIR + "walk", 11.0, true)
		FrameLoader.add_anim(frames, &"jump", RAJA_DIR + "jump", 12.0, false)
		FrameLoader.add_anim(frames, &"landing", RAJA_DIR + "landing", 12.0, false)
		FrameLoader.add_anim(frames, &"windup", RAJA_DIR + "attack_anticipation", 11.0, false)
		FrameLoader.add_anim(frames, &"attack", RAJA_DIR + "ground_slam", 13.0, false)
		FrameLoader.add_anim(frames, &"summon", RAJA_DIR + "summon_minions", 11.0, false)
		FrameLoader.add_anim(frames, &"phase2", RAJA_DIR + "phase_transition", 11.0, false)
		FrameLoader.add_anim(frames, &"hurt", RAJA_DIR + "hurt", 12.0, false)
		FrameLoader.add_anim(frames, &"stunned", RAJA_DIR + "stunned", 10.0, true)
		_add_kepeng_throw(frames)
		_add_raja_death(frames)
	else:
		FrameLoader.add_anim(frames, &"idle", ANIM_DIR + "idle", 8.0, true)
		FrameLoader.add_anim(frames, &"walk", ANIM_DIR + "walk", 10.0, true)
		FrameLoader.add_anim(frames, &"run", ANIM_DIR + "run", 13.0, true)
		FrameLoader.add_anim(frames, &"windup", ANIM_DIR + "attack_anticipation", 10.0, false)
		FrameLoader.add_anim(frames, &"attack", ANIM_DIR + "attack", 14.0, false)
		FrameLoader.add_anim(frames, &"steal", ANIM_DIR + "steal_spirit", 12.0, false)
		FrameLoader.add_anim(frames, &"hurt", ANIM_DIR + "hurt", 12.0, false)
		FrameLoader.add_anim(frames, &"stunned", ANIM_DIR + "stunned", 10.0, true)
		FrameLoader.add_anim(frames, &"death", ANIM_DIR + "death", 14.0, false)
	return frames


func _add_kepeng_throw(frames: SpriteFrames) -> void:
	var sheet := load(RAJA_DIR + "throw_sheet.png") as Texture2D
	frames.add_animation(&"throw")
	frames.set_animation_loop(&"throw", false)
	frames.set_animation_speed(&"throw", 8.0)
	for i in 6:
		var pose := AtlasTexture.new()
		pose.atlas = sheet
		pose.region = Rect2((i % 3) * 512, floori(i / 3.0) * 512, 512, 512)
		frames.add_frame(&"throw", pose)


func _add_raja_death(frames: SpriteFrames) -> void:
	# Durasi dalam detik: terhuyung, berlutut, lalu mengurai menjadi sukma.
	const DURATIONS := [0.10, 0.15, 0.12, 0.18, 0.24, 0.18, 0.18, 0.16, 0.10, 0.14, 0.16, 0.22]
	var sheet := load(RAJA_DIR + "death_sheet.png") as Texture2D
	frames.add_animation(&"death")
	frames.set_animation_loop(&"death", false)
	frames.set_animation_speed(&"death", 1.0)
	for i in DURATIONS.size():
		var pose := AtlasTexture.new()
		pose.atlas = sheet
		pose.region = Rect2((i % 4) * 512, floori(i / 4.0) * 512, 512, 512)
		frames.add_frame(&"death", pose, DURATIONS[i])


func _physics_process(delta: float) -> void:
	if _ai == AiState.DEAD:
		return

	_anim_time += delta
	_cooldown = maxf(_cooldown - delta, 0.0)
	_invul = maxf(_invul - delta, 0.0)
	if _aura != null:
		_aura.rotation += delta * (1.8 if _raja_phase2 else 0.9)
		var aura_sc := 0.46 if _ai in [AiState.SUMMON, AiState.PHASE2] else (0.40 if _ai in [AiState.WINDUP, AiState.THROW, AiState.PUSH] else 0.34)
		_aura.scale = _aura.scale.lerp(Vector2.ONE * aura_sc, minf(1.0, delta * 8.0))
		_aura.modulate = Color(1.0, 0.45, 0.25, 0.62) if _raja_phase2 else Color(1.0, 0.9, 0.55, 0.45)

	var ground := _check_ground(delta)
	if not ground.is_empty() and _vy >= 0.0:
		global_position.y = ground.position.y
		_vy = 0.0
		_step_ai(delta)
	else:
		_vy += GRAVITY * delta
		position.y += _vy * delta
		if global_position.y > pit_despawn_y:
			queue_free()
			return

	_sprite.flip_h = _dir < 0
	if variant == Variant.RAJA:
		_update_raja_motion(delta)
	else:
		_update_tuyul_motion(delta)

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
	var sees_player := dist <= _detect_range and dy <= (220.0 if variant == Variant.RAJA else 115.0)

	match _ai:
		AiState.PATROL:
			_move_patrol(speed, delta)
			_play_if_not(&"walk")
			if sees_player:
				if dist > 16.0:
					_dir = 1 if dx >= 0.0 else -1
				if not _alerted:
					_alerted = true
					_show_alert_brief()
					if variant == Variant.RAJA:
						AudioManager.play_sfx(SFX_DIR + "sfx_boss_roar.wav", -5.0)
					elif variant == Variant.THIEF:
						AudioManager.play_sfx(SFX_DIR + "sfx_tuyul_laugh.wav", -6.0)
					else:
						AudioManager.play_sfx(SFX_DIR + "sfx_tuyul_alert.wav", -6.0)
				_ai = AiState.CHASE
			else:
				_alerted = false

		AiState.CHASE:
			if not sees_player:
				_ai = AiState.PATROL
				return
			# Deadzone agar Tuyul tidak bergetar bolak-balik saat Poci melompat tepat di atasnya.
			if dist > 16.0:
				_dir = 1 if dx >= 0.0 else -1
			if variant == Variant.RAJA and _cooldown <= 0.0:
				_prune_summons()
				_vx = 0.0
				_choose_and_start_raja_move(dist, player)
				return
			elif variant == Variant.STRIKER and _cooldown <= 0.0 and dist <= 115.0:
				_vx = 0.0
				_start_windup(0.45)
				AudioManager.play_sfx(SFX_DIR + "sfx_tuyul_alert.wav", -5.0)
				return

			# Hentikan lari di tempat bila sudah mentok batas patroli/tepi jurang.
			var blocked_edge := (_dir < 0 and position.x <= patrol_min_x + 1.0) or (_dir > 0 and position.x >= patrol_max_x - 1.0)
			if blocked_edge or dist <= 16.0:
				_vx = move_toward(_vx, 0.0, 900.0 * delta)
				_play_if_not(&"idle")
			else:
				var chase_spd := speed * (1.45 if variant == Variant.PATROL else 1.2)
				_vx = move_toward(_vx, _dir * chase_spd, 680.0 * delta)
				position.x = clampf(position.x + _vx * delta, patrol_min_x, patrol_max_x)
				# Pakai siklus walk asli (kaki & tangan bergantian) yang dipercepat agar alami.
				_play_if_not(&"walk")

		AiState.WINDUP:
			_vx = move_toward(_vx, 0.0, 900.0 * delta)
			_timer -= delta
			_sprite.modulate = Color(1.35, 1.15, 0.85) if fmod(_timer * 18.0, 2.0) > 1.0 else _base_tint()
			if _timer <= 0.0:
				_sprite.modulate = _base_tint()
				_ai = AiState.ATTACK
				_timer = 0.88 if variant == Variant.RAJA else 0.36
				_leap_phase = 0.0
				_leap_start_x = position.x
				if player != null:
					_leap_target_x = clampf(player.global_position.x, patrol_min_x + 28.0, patrol_max_x - 28.0)
				else:
					_leap_target_x = clampf(position.x + _dir * 120.0, patrol_min_x + 28.0, patrol_max_x - 28.0)
				_attack_hit_done = false
				_sprite.play(&"jump" if variant == Variant.RAJA else &"attack")
				AudioManager.play_sfx(SFX_DIR + "sfx_enemy_attack.wav", -4.0)

		AiState.THROW:
			if not _sprite.is_playing():
				if _throws_left > 0 and sees_player:
					_begin_kepeng_throw(player)
				else:
					_cooldown = 1.15 if _raja_phase2 else 1.55
					_ai = AiState.PATROL

		AiState.PUSH:
			if not _sprite.is_playing():
				_cooldown = 1.45 if _raja_phase2 else 1.85
				_ai = AiState.PATROL

		AiState.ATTACK:
			_timer -= delta
			if variant == Variant.STRIKER:
				position.x = clampf(position.x + _dir * 220.0 * delta, patrol_min_x, patrol_max_x)
			elif variant == Variant.RAJA:
				# Lompat melengkung menuju posisi Poci (0.0..0.46s) lalu banting tanah + gelombang kejut kiri & kanan!
				_leap_phase = minf(_leap_phase + delta / 0.46, 1.0)
				if _leap_phase < 1.0:
					position.x = lerpf(_leap_start_x, _leap_target_x, _leap_phase)
				elif not _attack_hit_done:
					_attack_hit_done = true
					_sprite.play(&"attack")
					AudioManager.play_sfx("res://assets/audio/sfx/player/sfx_poci_ground_slam.wav", -4.0)
					VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_ground_slam_shockwave",
							global_position + Vector2(0.0, -18.0), 1.35, 20.0)
					VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_land_dust",
							global_position + Vector2(0.0, -12.0), 1.45, 16.0)
					# Luncurkan gelombang kejut ke kiri & kanan dari titik hantaman!
					_spawn_boss_wave(-1, 260.0, 0.85, 0.72)
					_spawn_boss_wave(1, 260.0, 0.85, 0.72)
					if player != null and absf(dx) <= 130.0 and absf(player.global_position.y - global_position.y) <= 68.0 and player.is_on_floor():
						player.take_damage(global_position.x, 1)
			if _timer <= 0.0:
				_cooldown = (1.25 if _raja_phase2 else 1.70) if variant == Variant.RAJA else 1.5
				_ai = AiState.STUNNED if variant == Variant.RAJA else AiState.PATROL
				if _ai == AiState.STUNNED:
					_timer = 0.70
					_sprite.play(&"stunned")

		AiState.SUMMON:
			_timer -= delta
			if not _attack_hit_done and _timer <= 0.35:
				_attack_hit_done = true
				_spawn_minion()
			if _timer <= 0.0:
				_cooldown = 1.6 if _raja_phase2 else 2.2
				_ai = AiState.PATROL

		AiState.PHASE2:
			_timer -= delta
			if _timer <= 0.0:
				_sprite.modulate = _base_tint()
				_cooldown = 0.4
				_ai = AiState.CHASE

		AiState.STUNNED:
			_timer -= delta
			if _timer <= 0.0:
				_sprite.modulate = _base_tint()
				_ai = AiState.PATROL


func _choose_and_start_raja_move(dist: float, player: Player) -> void:
	var seq := [RajaMove.KEPENG, RajaMove.JUMP_SLAM, RajaMove.KEPENG, RajaMove.SUMMON]
	var move: RajaMove = seq[_raja_move_idx % seq.size()]
	_raja_move_idx += 1
	if move == RajaMove.SUMMON and _summons.size() >= 2:
		move = RajaMove.JUMP_SLAM if dist <= 290.0 else RajaMove.KEPENG
	if move == RajaMove.JUMP_SLAM and (dist > 320.0 or player.global_position.y < global_position.y - 115.0):
		move = RajaMove.KEPENG

	if move == RajaMove.KEPENG:
		var feet_offset := player.global_position.y + Player.HALF_HEIGHT - global_position.y
		if dist <= RAJA_PUSH_RANGE and absf(feet_offset) <= 48.0:
			_begin_raja_push(player)
		else:
			_throws_left = 2 if _raja_phase2 else 1
			_begin_kepeng_throw(player)
	elif move == RajaMove.SUMMON:
		_ai = AiState.SUMMON
		_timer = 0.85
		_attack_hit_done = false
		_sprite.play(&"summon")
		AudioManager.play_sfx(SFX_DIR + "sfx_tuyul_laugh.wav", -4.0)
	else:
		_start_windup(0.45 if _raja_phase2 else 0.52)
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_attack_warning.wav", -4.0)
		VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_attack_warning_ring",
				global_position + Vector2(0.0, -54.0), 1.15, 18.0)


func _begin_kepeng_throw(player: Player) -> void:
	_ai = AiState.THROW
	_throws_left -= 1
	# Kunci sasaran saat tangan ditarik agar Poci sempat menghindar.
	_kepeng_target = player.global_position
	_dir = 1 if _kepeng_target.x >= global_position.x else -1
	_sprite.stop()
	_sprite.play(&"throw", 1.25 if _raja_phase2 else 1.0)
	AudioManager.play_sfx(SFX_DIR + "sfx_boss_attack_warning.wav", -6.0)


func _begin_raja_push(player: Player) -> void:
	_ai = AiState.PUSH
	_dir = 1 if player.global_position.x >= global_position.x else -1
	_sprite.stop()
	_sprite.play(&"throw", 1.15 if _raja_phase2 else 1.0)
	AudioManager.play_sfx(SFX_DIR + "sfx_boss_attack_warning.wav", -4.0, 0.85)
	VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_attack_warning_ring",
			global_position + Vector2(_dir * 32.0, -46.0), 0.8, 12.0)


func _on_raja_frame_changed() -> void:
	# Serangan dilepas saat telapak tangan terbuka pada frame kelima.
	if _sprite.animation != &"throw" or _sprite.frame != 4:
		return
	if _ai == AiState.PUSH:
		_spawn_boss_wave(_dir, 375.0, 0.25, 0.85, RAJA_PUSH_VELOCITY)
		AudioManager.play_sfx(SFX_DIR + "sfx_enemy_attack.wav", -2.0, 0.8)
		return
	if _ai != AiState.THROW:
		return
	var coin := Kepeng.new()
	coin.position = position + Vector2(_dir * 56.0, -57.0)
	get_parent().add_child(coin)
	raja_defeated.connect(coin.queue_free, CONNECT_ONE_SHOT)
	coin.launch(_kepeng_target, _dir, 425.0 if _raja_phase2 else 350.0)
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_attack.wav", -4.0, 1.25)


func _spawn_boss_wave(dir: int, spd: float, life: float, sc: float, push := Vector2.ZERO) -> void:
	var parent := get_parent() as Node2D
	if parent == null:
		return
	var wave := BossWave.new()
	wave.direction = dir
	wave.speed = spd
	wave.lifetime = life
	wave.wave_scale = sc
	wave.push_velocity = push
	if push != Vector2.ZERO:
		wave.tint = Color(0.65, 1.0, 0.86, 0.95)
		raja_defeated.connect(wave.queue_free, CONNECT_ONE_SHOT)
	else:
		wave.tint = Color(1.0, 0.55, 0.35, 0.95) if _raja_phase2 else Color(1.0, 0.86, 0.35, 0.95)
	wave.position = position + Vector2(float(dir) * 34.0, 0.0)
	parent.add_child(wave)


func _update_raja_motion(delta: float) -> void:
	var target_offset := Vector2.ZERO
	var target_scale := Vector2.ONE * _base_sprite_scale
	var target_rot := 0.0
	match _ai:
		AiState.PATROL, AiState.CHASE:
			# Tetap menapak tanah (tanpa melayang); cukup ayunan halus seirama langkah!
			var spd := absf(_vx)
			if spd > 10.0:
				var freq := 7.5 if _ai == AiState.CHASE else 5.5
				var step := absf(sin(_anim_time * freq))
				target_scale = Vector2(_base_sprite_scale * (1.02 - step * 0.03), _base_sprite_scale * (0.98 + step * 0.03))
				target_rot = sin(_anim_time * freq) * 0.035
		AiState.WINDUP:
			target_offset.y = 5.0
			target_scale = Vector2(_base_sprite_scale * 1.12, _base_sprite_scale * 0.88)
		AiState.THROW:
			target_rot = -_dir * 0.04 if _sprite.frame < 3 else 0.0
		AiState.PUSH:
			target_rot = _dir * (-0.10 if _sprite.frame < 4 else 0.13)
			target_offset.x = _dir * (-5.0 if _sprite.frame < 4 else 10.0)
		AiState.ATTACK:
			if _leap_phase < 1.0:
				var arc := sin(_leap_phase * PI)
				target_offset.y = -arc * 120.0
				target_scale = Vector2(_base_sprite_scale * 0.92, _base_sprite_scale * 1.10)
			else:
				target_offset.y = 6.0
				target_scale = Vector2(_base_sprite_scale * 1.18, _base_sprite_scale * 0.84)
		AiState.SUMMON, AiState.PHASE2:
			target_offset.y = -12.0 - sin(_anim_time * 7.0) * 4.0
		AiState.STUNNED:
			target_rot = sin(_anim_time * 18.0) * 0.07
	_sprite.position = _sprite.position.lerp(_base_sprite_pos + target_offset, minf(1.0, delta * 18.0))
	_hp_bg.position.y = RAJA_BAR_Y + _sprite.position.y - _base_sprite_pos.y
	_sprite.scale = _sprite.scale.lerp(target_scale, minf(1.0, delta * 16.0))
	_sprite.rotation = lerpf(_sprite.rotation, target_rot, minf(1.0, delta * 16.0))


func _start_windup(duration: float) -> void:
	_ai = AiState.WINDUP
	_timer = duration
	_sprite.play(&"windup")


func _spawn_minion() -> void:
	var parent := get_parent()
	if parent == null:
		return
	var m := Tuyul.new()
	m.variant = Variant.PATROL
	var spawn_x := clampf(global_position.x + _dir * 52.0, patrol_min_x + 24.0, patrol_max_x - 24.0)
	m.position = Vector2(spawn_x, global_position.y)
	m.patrol_min_x = patrol_min_x
	m.patrol_max_x = patrol_max_x
	parent.add_child(m)
	_summons.append(m)
	VfxOnce.spawn(parent as Node2D, "res://assets/effects/vfx_teleport_burst", Vector2(spawn_x, global_position.y - 32.0), 0.75, 22.0)


func _prune_summons() -> void:
	for index in range(_summons.size() - 1, -1, -1):
		if not is_instance_valid(_summons[index]):
			_summons.remove_at(index)


func _update_tuyul_motion(delta: float) -> void:
	var spd := absf(_vx)
	if _sprite.animation == &"walk":
		_sprite.speed_scale = clampf(spd / 62.0, 0.75, 1.65)
	else:
		_sprite.speed_scale = 1.0

	var target_rot := 0.0
	var target_y := 0.0
	if _ai == AiState.PATROL or _ai == AiState.CHASE:
		# Condong sedikit ke arah gerak saat berlari cepat agar terasa natural.
		target_rot = clampf(_vx / 140.0, -1.0, 1.0) * 0.11
		if spd > 12.0:
			target_y = -absf(sin(_anim_time * (7.0 + spd * 0.04))) * 2.5
	elif _ai == AiState.STUNNED:
		target_rot = sin(_anim_time * 16.0) * 0.07
	_sprite.rotation = lerpf(_sprite.rotation, target_rot, minf(1.0, delta * 14.0))
	_sprite.position.y = lerpf(_sprite.position.y, _base_sprite_pos.y + target_y, minf(1.0, delta * 16.0))


func _move_patrol(target_speed: float, delta: float) -> void:
	_vx = move_toward(_vx, _dir * target_speed, 540.0 * delta)
	position.x += _vx * delta
	if position.x >= patrol_max_x:
		position.x = patrol_max_x
		_dir = -1
	elif position.x <= patrol_min_x:
		position.x = patrol_min_x
		_dir = 1


func _play_if_not(anim: StringName) -> void:
	if _sprite.animation != anim and _sprite.sprite_frames.has_animation(anim):
		_sprite.play(anim)


func _base_tint() -> Color:
	match variant:
		Variant.THIEF:
			return Color(1.0, 0.97, 0.72)
		Variant.STRIKER:
			return Color(0.78, 0.92, 1.0)
		_:
			return Color.WHITE


func _show_alert_brief() -> void:
	if _alert_icon == null:
		return
	_alert_icon.visible = true
	var tw := create_tween()
	tw.tween_interval(0.55)
	tw.tween_callback(func() -> void:
		if is_instance_valid(_alert_icon):
			_alert_icon.visible = false
	)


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
		if variant == Variant.THIEF and _cooldown <= 0.0:
			var stolen := GameState.steal_spirit(2)
			_stolen_spirit += stolen
			_cooldown = 1.6
			_ai = AiState.STUNNED
			_timer = 0.55
			_sprite.play(&"steal")
			AudioManager.play_sfx(SFX_DIR + "sfx_tuyul_laugh.wav", -4.0)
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
	if variant == Variant.RAJA and not _raja_phase2 and _hp * 2 <= _max_hp:
		_raja_phase2 = true
		_hp_fill.color = Color(1.0, 0.43, 0.19)
		_raja_move_idx = 0
		_ai = AiState.PHASE2
		_timer = 0.95
		_invul = 0.95
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_phase_transition.wav", -3.0)
		_sprite.modulate = Color(1.3, 0.85, 0.85)
		_sprite.play(&"phase2")
		return
	AudioManager.play_sfx(SFX_DIR + "sfx_enemy_hurt.wav", -4.0)
	_ai = AiState.STUNNED
	_timer = 0.70 if variant == Variant.RAJA else 0.55
	_sprite.modulate = Color(1.4, 0.75, 0.75)
	_sprite.play(&"hurt")


func _defeat(grant_sukma: bool = true) -> void:
	_ai = AiState.DEAD
	set_deferred("monitoring", false)
	if _hp_bg != null:
		_hp_bg.visible = false
	if _alert_icon != null:
		_alert_icon.visible = false
	if _stolen_spirit > 0:
		GameState.add_spirit(_stolen_spirit)
	var score_reward := 300 if variant == Variant.RAJA else (90 if variant == Variant.STRIKER else (80 if variant == Variant.THIEF else 50))
	GameState.add_score(score_reward)
	if variant == Variant.RAJA:
		set_deferred("monitorable", false)
		raja_defeated.emit()
		if grant_sukma:
			GameState.add_sukma(GameState.STOMP_SUKMA_GAIN)
		AudioManager.play_sfx(SFX_DIR + "sfx_boss_defeat.wav", -3.0)
		if _aura != null:
			create_tween().tween_property(_aura, "modulate:a", 0.0, 0.35)
		# Turun ke tanah bila pukulan terakhir mengenai Raja saat melompat.
		var landing := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		landing.tween_property(_sprite, "position", _base_sprite_pos, 0.25)
	else:
		AudioManager.play_sfx(SFX_DIR + "sfx_enemy_defeat.wav", -4.0)
		VfxOnce.spawn(get_parent() as Node2D, "res://assets/effects/vfx_enemy_defeat",
				global_position + Vector2(0.0, -40.0), 0.7, 24.0)
		_sprite.position = _base_sprite_pos
	_sprite.scale = Vector2.ONE * _base_sprite_scale
	_sprite.rotation = 0.0
	_sprite.speed_scale = 1.0
	_sprite.modulate = Color.WHITE
	_sprite.play(&"death")
	await _sprite.animation_finished
	queue_free()
