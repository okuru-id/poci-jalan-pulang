class_name TouchControls
extends CanvasLayer
## Kontrol sentuh 2 jempol ultra-simpel (Opsi 2):
## - Sisi kiri layar (floating di separuh kiri):
##     geser kiri/kanan = jalan, tarik bawah = turun papan kayu.
##     (Lompat dilepas dari joystick agar anak tidak pernah salah lompat.)
## - Sisi kanan layar (hanya 2 tombol besar + 1 tombol kontekstual):
##     1. LOMPAT: tombol besar di pojok kanan bawah (variable jump, double jump, pogo).
##     2. SKILL PINTAR:
##        - di tanah & punya Spirit = Ludah Pocong (ketuk)
##        - di udara atau Spirit kosong = Dash (ketuk)
##        - di tanah saat terluka & Sukma >= 33 = tahan untuk Pulih 1 hati
##     3. MARAH: muncul terpisah hanya ketika Spirit >= RAGE_SPIRIT_COST (dan belum dalam mode marah).
## - Di PC (non-sentuh), tombol aksi keyboard tetap tampil dengan petunjuk tombol.
## Pakai --touch untuk memaksa tata letak sentuh di desktop.

const DIR := "res://assets/ui/controls/"
const FONT := preload("res://assets/fonts/fredoka_variable.ttf")
const TEX_JUMP := preload("res://assets/ui/controls/ui_ctrl_jump.png")
const TEX_ABILITY := preload("res://assets/ui/controls/ui_ctrl_ability.png")
const TEX_INTERACT := preload("res://assets/ui/controls/ui_ctrl_interact.png")
const TEX_PRESSED_RING := preload("res://assets/ui/controls/ui_ctrl_pressed_ring.png")
const TEX_CHARGE_RING := preload("res://assets/ui/controls/ui_ctrl_charge_ring.png")
const RAGE_PORTRAIT := preload("res://assets/characters/poci/blender/poci_marah_portrait.png")

const PC_SIZE := 72.0
const LEFT_MARGIN := 52.0
const RIGHT_MARGIN := 52.0
const BOTTOM_MARGIN := 48.0
const STICK_DEADZONE := 0.22
const STICK_DOWN_ZONE := 0.65
const STICK_GRAB_FACTOR := 1.45
const RETURN_SPEED := 1400.0
const SMART_HEAL_HOLD_DELAY := 0.18
const SPIT_PULSE_TIME := 0.06

enum SmartMode { IDLE, PENDING_HEAL_OR_SPIT, HOLDING_HEAL, DIRECT_ACTION }

var _touch_layout: bool
var _buttons: Array[TouchScreenButton] = []
var _jump: TouchScreenButton
var _dash: TouchScreenButton
var _spit: TouchScreenButton
var _rage: TouchScreenButton
var _stick: VirtualJoystick
var _action_pad: RightActionPad
var _stick_hint: Label
var _player_ref: Player

var _stick_center := Vector2.ZERO
var _stick_home := Vector2.ZERO
var _stick_radius := 86.0
var _knob_radius := 34.0
var _nav_touch_index := -1
var _nav_origin := Vector2.ZERO
var _nav_offset := Vector2.ZERO
var _nav_held := {}
var _returning_home := false

var _right_touches := {}
var _smart_touch_index := -1
var _smart_mode: SmartMode = SmartMode.IDLE
var _smart_hold_timer := 0.0
var _smart_direct_action := ""
var _spit_pulse_timer := 0.0
var _applied_actions := {}


func _ready() -> void:
	layer = 9
	_touch_layout = is_touch_layout_active()
	_stick = VirtualJoystick.new()
	add_child(_stick)
	if _touch_layout:
		_action_pad = RightActionPad.new()
		add_child(_action_pad)
		_stick_hint = _make_stick_hint("← → jalan · ↓ turun papan", false, true)
	else:
		_jump = _make_button("ui_ctrl_jump.png", "jump")
		_dash = _make_button("ui_ctrl_ability.png", "dash")
		_spit = _make_button("ui_ctrl_interact.png", "spit")
		_spit.self_modulate = Color(0.65, 1.0, 0.78, 0.75)
		_rage = _make_button("ui_ctrl_ability.png", "rage")
		_rage.self_modulate = Color(1.4, 0.5, 0.52, 0.75)
		var portrait := Sprite2D.new()
		portrait.texture = RAGE_PORTRAIT
		portrait.scale = Vector2.ONE * 0.82
		portrait.position = Vector2(80.0, 78.0)
		_rage.add_child(portrait)
		var rage_cost := "%d Spirit" % GameState.RAGE_SPIRIT_COST
		var spit_cost := "%d Spirit" % GameState.SPIT_SPIRIT_COST
		_add_badge(_jump, "Spasi / W", "Turun · S + Spasi")
		_add_badge(_dash, "Shift / X", "Dash · tahan pulih (Sukma)")
		_add_badge(_spit, "F / C", "Ludah · " + spit_cost)
		_add_badge(_rage, "R", "Marah · " + rage_cost)
		_stick_hint = _make_stick_hint("A/D / panah · S = turun", true)
	GameState.sukma_changed.connect(_on_resource_changed)
	GameState.spirit_changed.connect(_on_resource_changed)
	GameState.health_changed.connect(_on_health_changed)
	_on_resource_changed(0)
	get_viewport().size_changed.connect(_layout)
	_layout()


## Tata letak sentuh aktif di perangkat mobile, layar sentuh, atau saat --touch.
static func is_touch_layout_active() -> bool:
	if "--no-touch" in OS.get_cmdline_user_args():
		return false
	return DisplayServer.is_touchscreen_available() \
		or OS.has_feature("mobile") \
		or "--touch" in OS.get_cmdline_user_args()


func _exit_tree() -> void:
	_nav_touch_index = -1
	_nav_offset = Vector2.ZERO
	_nav_held.clear()
	_right_touches.clear()
	_smart_touch_index = -1
	_smart_mode = SmartMode.IDLE
	_smart_hold_timer = 0.0
	_smart_direct_action = ""
	_spit_pulse_timer = 0.0
	_sync_actions()


func _on_resource_changed(_amount: int) -> void:
	if _spit != null:
		_spit.modulate.a = 1.0 if GameState.spirit >= GameState.SPIT_SPIRIT_COST else 0.55
	if _rage != null:
		_rage.modulate.a = 1.0 if GameState.spirit >= GameState.RAGE_SPIRIT_COST else 0.55
	_refresh_action_pad()


func _on_health_changed(_health: int, _max_health: int) -> void:
	_refresh_action_pad()


func _make_button(file: String, action: String) -> TouchScreenButton:
	var button := TouchScreenButton.new()
	button.texture_normal = load(DIR + file)
	button.action = action
	var factor := PC_SIZE / button.texture_normal.get_width()
	button.scale = Vector2.ONE * factor
	button.self_modulate.a = 0.75
	_buttons.append(button)
	add_child(button)
	return button


func _make_stick_hint(text: String, boxed: bool, centered := false) -> Label:
	var label := Label.new()
	label.text = text
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", 15 if boxed else 13)
	label.add_theme_color_override("font_color", Color("#ffdc82"))
	if centered:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if boxed:
		var style := StyleBoxFlat.new()
		style.bg_color = Color("#10192bf5")
		style.border_color = Color("#ffdc82")
		style.set_border_width_all(1)
		style.set_corner_radius_all(7)
		style.content_margin_left = 8.0
		style.content_margin_right = 8.0
		style.content_margin_top = 2.0
		style.content_margin_bottom = 2.0
		label.add_theme_stylebox_override("normal", style)
	else:
		label.add_theme_color_override("font_outline_color", Color("#10192b"))
		label.add_theme_constant_override("outline_size", 5)
	add_child(label)
	return label


func _process(delta: float) -> void:
	for button in _buttons:
		var alpha := 1.0 if Input.is_action_pressed(button.action) else 0.75
		if button.self_modulate.a != alpha:
			button.self_modulate.a = alpha
	if not _touch_layout:
		_refresh_stick_visuals()
		return
	if _spit_pulse_timer > 0.0:
		_spit_pulse_timer = maxf(_spit_pulse_timer - delta, 0.0)
		if _spit_pulse_timer == 0.0:
			_sync_actions()
	if _smart_touch_index != -1 and _smart_mode == SmartMode.PENDING_HEAL_OR_SPIT:
		if not _player_on_floor():
			_smart_mode = SmartMode.DIRECT_ACTION
			_smart_direct_action = "dash"
			_action_pad.flash_button(&"smart", Color(0.68, 0.82, 1.0))
			_sync_actions()
		elif not _can_heal_now():
			_smart_mode = SmartMode.DIRECT_ACTION
			_smart_direct_action = "spit" if _can_spit_now() else "dash"
			_sync_actions()
		else:
			_smart_hold_timer += delta
			if _smart_hold_timer >= SMART_HEAL_HOLD_DELAY:
				_smart_mode = SmartMode.HOLDING_HEAL
				_smart_direct_action = "dash"
				_action_pad.flash_button(&"smart", Color(0.55, 1.0, 0.72))
				_sync_actions()
	if _nav_touch_index == -1 and _returning_home:
		_stick_center = _stick_center.move_toward(_stick_home, RETURN_SPEED * delta)
		_stick.configure(_stick_center, _stick_radius, _knob_radius)
		if _stick_center.is_equal_approx(_stick_home):
			_stick_center = _stick_home
			_returning_home = false
			_stick.configure(_stick_center, _stick_radius, _knob_radius)
	_refresh_action_pad()


# ------------------------------------------------------------ player info ----

func _get_player() -> Player:
	if is_instance_valid(_player_ref):
		return _player_ref
	var tree := get_tree()
	if tree == null:
		return null
	_player_ref = tree.get_first_node_in_group("player") as Player
	return _player_ref


func _player_on_floor() -> bool:
	var p := _get_player()
	return p != null and p.is_on_floor()


func _is_player_enraged() -> bool:
	var p := _get_player()
	return p != null and p.is_enraged()


func _can_heal_now() -> bool:
	return _player_on_floor() \
		and GameState.health < GameState.max_health \
		and GameState.sukma >= GameState.HEAL_SUKMA_COST


func _can_spit_now() -> bool:
	return _player_on_floor() and GameState.spirit >= GameState.SPIT_SPIRIT_COST


func _is_rage_visible() -> bool:
	return GameState.spirit >= GameState.RAGE_SPIRIT_COST and not _is_player_enraged()


func _get_smart_visual_kind() -> StringName:
	if _smart_touch_index != -1 and (
		_smart_mode == SmartMode.HOLDING_HEAL
		or (_smart_direct_action == "dash" and _can_heal_now())
	):
		return &"healing"
	if _can_heal_now():
		return &"heal_spit_ready" if _can_spit_now() else &"heal_dash_ready"
	if _can_spit_now():
		return &"spit"
	return &"dash"


# ------------------------------------------------------------- input ----

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed:
			_on_touch_down(event.index, event.position)
		else:
			_on_touch_up(event.index)
	elif event is InputEventScreenDrag and event.index == _nav_touch_index:
		_update_nav(event.position)


func _on_touch_down(index: int, pos: Vector2) -> void:
	if _touch_layout and _action_pad != null:
		var hit := _action_pad.hit_test(pos, _is_rage_visible())
		if hit == &"jump":
			_right_touches[index] = &"jump"
			_action_pad.flash_button(&"jump", Color(0.65, 0.96, 1.0))
			_sync_actions()
			_refresh_action_pad()
			return
		if hit == &"rage":
			_right_touches[index] = &"rage"
			_action_pad.flash_button(&"rage", Color(1.0, 0.45, 0.4))
			_sync_actions()
			_refresh_action_pad()
			return
		if hit == &"smart":
			if _smart_touch_index == -1:
				_on_smart_press(index)
			return

	if _nav_touch_index != -1 or not _in_nav_grab_zone(pos):
		return
	_nav_touch_index = index
	_returning_home = false
	if _touch_layout:
		_move_stick_to_touch(pos)
	_nav_origin = pos
	_update_nav(pos)


func _on_touch_up(index: int) -> void:
	var changed := false
	if _right_touches.has(index):
		_right_touches.erase(index)
		changed = true
	if index == _smart_touch_index:
		_on_smart_release()
		changed = true
	if index == _nav_touch_index:
		_nav_touch_index = -1
		_nav_offset = Vector2.ZERO
		_nav_held.clear()
		if _touch_layout and not _stick_center.is_equal_approx(_stick_home):
			_returning_home = true
		changed = true
	if not changed:
		return
	_sync_actions()
	_refresh_stick_visuals()
	_refresh_action_pad()


func _on_smart_press(index: int) -> void:
	_smart_touch_index = index
	_smart_hold_timer = 0.0
	if _can_heal_now() and _can_spit_now():
		_smart_mode = SmartMode.PENDING_HEAL_OR_SPIT
		_smart_direct_action = ""
	elif _can_heal_now():
		# Sukma cukup untuk pulih, tapi Spirit kosong: ketuk cepat = dash, tahan = pulih.
		_smart_mode = SmartMode.DIRECT_ACTION
		_smart_direct_action = "dash"
		_action_pad.flash_button(&"smart", Color(0.55, 1.0, 0.72))
	elif _can_spit_now():
		_smart_mode = SmartMode.DIRECT_ACTION
		_smart_direct_action = "spit"
		_action_pad.flash_button(&"smart", Color(0.48, 0.96, 0.78))
	else:
		_smart_mode = SmartMode.DIRECT_ACTION
		_smart_direct_action = "dash"
		_action_pad.flash_button(&"smart", Color(0.68, 0.82, 1.0))
	_sync_actions()
	_refresh_action_pad()


func _on_smart_release() -> void:
	if _smart_mode == SmartMode.PENDING_HEAL_OR_SPIT:
		if _can_spit_now():
			_spit_pulse_timer = SPIT_PULSE_TIME
			_action_pad.flash_button(&"smart", Color(0.48, 0.96, 0.78))
	_smart_touch_index = -1
	_smart_mode = SmartMode.IDLE
	_smart_hold_timer = 0.0
	_smart_direct_action = ""


func _in_nav_grab_zone(pos: Vector2) -> bool:
	if _touch_layout:
		# Separuh layar kiri memunculkan joystick di bawah jempol kiri.
		var view := get_viewport().get_visible_rect().size
		return pos.x < view.x * 0.5
	return pos.distance_to(_stick_center) <= _stick_radius * STICK_GRAB_FACTOR


func _move_stick_to_touch(pos: Vector2) -> void:
	var view := get_viewport().get_visible_rect().size
	var pad := _stick_radius + 14.0
	var max_x := maxf(pad, view.x * 0.5 - _stick_radius * 0.35)
	_stick_center = Vector2(
		clampf(pos.x, pad, max_x),
		clampf(pos.y, pad, maxf(pad, view.y - pad)))
	_stick.configure(_stick_center, _stick_radius, _knob_radius)


func _nav_max_travel() -> float:
	return maxf(24.0, _stick_radius - _knob_radius * 0.85)


func _update_nav(pos: Vector2) -> void:
	var raw := pos - _nav_origin
	var max_travel := _nav_max_travel()
	var offset := raw
	if offset.length() > max_travel:
		offset = offset.normalized() * max_travel
	_nav_offset = offset
	var nx := offset.x / max_travel
	var ny := offset.y / max_travel
	_nav_held.clear()
	if nx <= -STICK_DEADZONE:
		_nav_held["move_left"] = true
	elif nx >= STICK_DEADZONE:
		_nav_held["move_right"] = true
	# Tarik ke bawah untuk turun dari papan kayu one-way (tidak ada lompat di joystick).
	if ny >= STICK_DOWN_ZONE:
		_nav_held["move_down"] = true
	_sync_actions()
	_refresh_stick_visuals()


func _sync_actions() -> void:
	var desired := {}
	for action in _nav_held.keys():
		desired[action] = true
	for slot in _right_touches.values():
		if slot == &"jump":
			desired["jump"] = true
		elif slot == &"rage":
			desired["rage"] = true
	if _smart_touch_index != -1 and not _smart_direct_action.is_empty():
		desired[_smart_direct_action] = true
	if _spit_pulse_timer > 0.0:
		desired["spit"] = true
	for action in _applied_actions.keys():
		if not desired.has(action):
			Input.action_release(action)
			_applied_actions.erase(action)
	for action in desired.keys():
		if not _applied_actions.has(action):
			Input.action_press(action)
			_applied_actions[action] = true


func _refresh_stick_visuals() -> void:
	if _stick == null:
		return
	var nav_dir := Vector2(
		(-1.0 if _nav_held.has("move_left") else 0.0) + (1.0 if _nav_held.has("move_right") else 0.0),
		1.0 if _nav_held.has("move_down") else 0.0)
	_stick.set_state(_nav_offset, nav_dir, _nav_touch_index != -1)


func _refresh_action_pad() -> void:
	if _action_pad == null:
		return
	var pressed := {}
	for slot in _right_touches.values():
		pressed[slot] = true
	if _smart_touch_index != -1:
		pressed[&"smart"] = true
	_action_pad.set_state(pressed, _get_smart_visual_kind(), _is_rage_visible())


# --------------------------------------------------------------- label -----

func _add_badge(button: TouchScreenButton, keys: String, hint: String = "") -> void:
	var accent := Color("#7af5c7") if button == _spit else Color("#ffdc82")
	if button == _rage:
		accent = Color("#ff998a")
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#10192bf5")
	style.border_color = accent
	style.set_border_width_all(1)
	style.set_corner_radius_all(7)
	style.content_margin_left = 8.0
	style.content_margin_right = 8.0
	style.content_margin_top = 2.0
	style.content_margin_bottom = 2.0

	var badge := _button_label(button, keys, 16)
	badge.add_theme_color_override("font_color", accent)
	badge.add_theme_stylebox_override("normal", style)
	var diameter := button.texture_normal.get_width() * button.scale.x
	var center := Vector2(diameter * 0.5, diameter - 4.0)
	badge.position = (center - badge.get_combined_minimum_size() * 0.5) / button.scale.x
	if not hint.is_empty():
		var caption := _button_label(button, hint, 13)
		caption.add_theme_color_override("font_outline_color", Color("#10192b"))
		caption.add_theme_constant_override("outline_size", 4)
		var half_width := caption.get_combined_minimum_size().x * 0.5
		caption.position = (center + Vector2(-half_width, 15.0)) / button.scale.x


func _button_label(button: TouchScreenButton, text: String, font_size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", font_size)
	label.scale = Vector2.ONE / button.scale.x
	button.add_child(label)
	return label


func _layout() -> void:
	var size := get_viewport().get_visible_rect().size
	if not _touch_layout:
		var y := size.y - PC_SIZE - 44.0
		_stick_radius = 66.0
		_knob_radius = 25.0
		_stick_center = Vector2(28.0 + _stick_radius, size.y - 44.0 - _stick_radius)
		_stick_home = _stick_center
		_stick.configure(_stick_center, _stick_radius, _knob_radius)
		_place_stick_hint(false)
		_jump.position = Vector2(size.x - PC_SIZE - 44.0, y)
		_dash.position = _jump.position - Vector2(148.0, 0.0)
		_spit.position = _dash.position - Vector2(148.0, 0.0)
		_rage.position = _spit.position - Vector2(128.0, 0.0)
		return

	# Mode sentuh: joystick sederhana di kiri bawah (floating di separuh kiri)
	# + 2 tombol besar di kanan bawah (Lompat & Skill Pintar) + Marah kontekstual.
	_stick_radius = 86.0
	_knob_radius = 34.0
	_stick_home = Vector2(LEFT_MARGIN + _stick_radius, size.y - BOTTOM_MARGIN - _stick_radius)
	if _nav_touch_index == -1:
		_stick_center = _stick_home
	_stick.configure(_stick_center, _stick_radius, _knob_radius)
	_place_stick_hint(true)
	if _action_pad != null:
		_action_pad.configure(size)
		_refresh_action_pad()


func _place_stick_hint(above: bool) -> void:
	if _stick_hint == null:
		return
	var view := get_viewport().get_visible_rect().size
	var label_size := _stick_hint.get_combined_minimum_size()
	var anchor := _stick_home if _touch_layout else _stick_center
	var y := anchor.y - _stick_radius - label_size.y - 8.0 if above \
		else anchor.y + _stick_radius + 4.0
	var x := clampf(anchor.x - label_size.x * 0.5, 8.0, maxf(8.0, view.x - label_size.x - 8.0))
	_stick_hint.position = Vector2(x, maxf(8.0, y))


# Joystick navigasi kiri (kiri/kanan + tarik bawah turun papan), gaya kaca gelap asli Poci.
class VirtualJoystick extends Control:
	const BASE_FILL := Color("10192b")
	const INNER_FILL := Color("1c2438")
	const KNOB_FILL := Color("50546a")
	const KNOB_FILL_ACTIVE := Color("5e637d")
	const KNOB_OUTLINE := Color("2a2c3d")
	const ACCENT_MINT := Color("b8f4e8")
	const ACCENT_LAVENDER := Color("d6c8f5")
	const ACCENT_GOLD := Color("ffdc82")
	var center := Vector2.ZERO
	var radius := 86.0
	var knob_radius := 34.0
	var knob_offset := Vector2.ZERO
	var nav_dir := Vector2.ZERO
	var active := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func configure(c: Vector2, r: float, kr: float) -> void:
		center = c
		radius = r
		knob_radius = kr
		position = Vector2.ZERO
		size = get_viewport_rect().size if is_inside_tree() else c * 2.0
		queue_redraw()

	func set_state(offset: Vector2, dir: Vector2, is_active: bool) -> void:
		if knob_offset == offset and nav_dir == dir and active == is_active:
			return
		knob_offset = offset
		nav_dir = dir
		active = is_active
		queue_redraw()

	func _draw() -> void:
		var base_a := 0.62 if active else 0.44
		# Landasan kaca gelap transparan.
		draw_circle(center, radius, Color(BASE_FILL, base_a * 0.72))
		draw_circle(center, radius - 4.0, Color(INNER_FILL, base_a))
		draw_arc(center, radius - 1.5, 0.0, TAU, 56,
			Color(ACCENT_MINT if active else ACCENT_LAVENDER, 0.78 if active else 0.46), 2.5, true)
		# Kilau atas lembut.
		draw_arc(center, radius - 7.0, -PI * 0.78, -PI * 0.22, 24, Color(1.0, 1.0, 1.0, 0.16), 2.5, true)
		# Penanda arah Kiri, Kanan, dan Bawah (turun papan).
		var dist := radius * 0.74
		var sz := maxf(6.0, radius * 0.11)
		_chevron(center + Vector2(-dist, 0.0), Vector2(-1.0, 0.0), sz, nav_dir.x < 0.0, false)
		_chevron(center + Vector2(dist, 0.0), Vector2(1.0, 0.0), sz, nav_dir.x > 0.0, false)
		_chevron(center + Vector2(0.0, dist), Vector2(0.0, 1.0), sz * 0.85, nav_dir.y > 0.0, true)
		# Knob pegangan tengah.
		_draw_knob(center + knob_offset)

	func _chevron(pos: Vector2, dir: Vector2, sz: float, lit: bool, is_down: bool) -> void:
		var perp := Vector2(-dir.y, dir.x)
		var col := Color(ACCENT_GOLD if is_down else ACCENT_MINT, 0.98) if lit \
			else Color(ACCENT_LAVENDER, 0.34 if is_down else 0.50)
		var pts := PackedVector2Array([
			pos - dir * (sz * 0.55) - perp * sz,
			pos + dir * (sz * 0.65),
			pos - dir * (sz * 0.55) + perp * sz,
		])
		draw_polyline(pts, col, 2.8 if lit else 2.2, true)

	func _draw_knob(kp: Vector2) -> void:
		draw_circle(kp + Vector2(0.0, 3.0), knob_radius, Color(0.0, 0.0, 0.0, 0.34))
		var fill := KNOB_FILL_ACTIVE if active else KNOB_FILL
		draw_circle(kp, knob_radius, Color(fill, 0.95 if active else 0.86))
		draw_arc(kp, knob_radius, 0.0, TAU, 40, Color(KNOB_OUTLINE, 0.95), 3.0, true)
		var ring_col := ACCENT_MINT if active else ACCENT_LAVENDER
		draw_arc(kp, knob_radius - 3.5, 0.0, TAU, 40, Color(ring_col, 0.92 if active else 0.72), 3.0, true)
		draw_arc(kp, knob_radius - 8.5, -PI * 0.78, -PI * 0.22, 20, Color(1.0, 1.0, 1.0, 0.75), 2.5, true)
		draw_circle(kp, knob_radius * 0.24, Color(ring_col, 0.40 if active else 0.22))
		draw_arc(kp, knob_radius * 0.24, 0.0, TAU, 24, Color(ring_col, 0.85 if active else 0.55), 1.8, true)


# Panel tombol sisi kanan (khusus mode sentuh):
# 2 tombol besar (Lompat + Skill Pintar) + tombol Marah kontekstual saat Spirit cukup.
class RightActionPad extends Control:
	const JUMP_RADIUS := 60.0
	const SMART_RADIUS := 50.0
	const RAGE_RADIUS := 44.0
	const FLASH_TIME := 0.26
	const LABEL_OUTLINE := Color("#10192b")

	var jump_pos := Vector2.ZERO
	var smart_pos := Vector2.ZERO
	var rage_pos := Vector2.ZERO
	var pressed_buttons := {}
	var smart_kind: StringName = &"dash"
	var rage_visible := false
	var _flash_slot: StringName = &""
	var _flash_color := Color.WHITE
	var _flash_time := 0.0
	var _pulse_time := 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func _process(delta: float) -> void:
		var needs_redraw := false
		if _flash_time > 0.0:
			_flash_time = maxf(_flash_time - delta, 0.0)
			needs_redraw = true
		if smart_kind in [&"heal_spit_ready", &"heal_dash_ready", &"healing"] or rage_visible:
			_pulse_time += delta
			needs_redraw = true
		if needs_redraw:
			queue_redraw()

	func configure(view: Vector2) -> void:
		position = Vector2.ZERO
		size = view
		jump_pos = Vector2(
			view.x - TouchControls.RIGHT_MARGIN - JUMP_RADIUS,
			view.y - TouchControls.BOTTOM_MARGIN - JUMP_RADIUS)
		smart_pos = jump_pos + Vector2(-142.0, -34.0)
		rage_pos = jump_pos + Vector2(-12.0, -142.0)
		queue_redraw()

	func set_state(pressed: Dictionary, kind: StringName, show_rage: bool) -> void:
		if pressed_buttons == pressed and smart_kind == kind and rage_visible == show_rage:
			return
		pressed_buttons = pressed.duplicate()
		smart_kind = kind
		rage_visible = show_rage
		queue_redraw()

	func flash_button(slot: StringName, color: Color) -> void:
		_flash_slot = slot
		_flash_color = color
		_flash_time = FLASH_TIME
		queue_redraw()

	func hit_test(pos: Vector2, show_rage: bool) -> StringName:
		var candidates := [
			[&"jump", jump_pos, JUMP_RADIUS * 1.25],
			[&"smart", smart_pos, SMART_RADIUS * 1.22],
		]
		if show_rage:
			candidates.append([&"rage", rage_pos, RAGE_RADIUS * 1.22])
		var best_slot := &""
		var best_dist := INF
		for item in candidates:
			var d := pos.distance_to(item[1] as Vector2)
			if d <= float(item[2]) and d < best_dist:
				best_dist = d
				best_slot = item[0] as StringName
		return best_slot

	func _draw() -> void:
		_draw_jump()
		_draw_smart()
		if rage_visible:
			_draw_rage()
		if _flash_time > 0.0:
			var t := _flash_time / FLASH_TIME
			var fp := jump_pos
			var fr := JUMP_RADIUS
			if _flash_slot == &"smart":
				fp = smart_pos
				fr = SMART_RADIUS
			elif _flash_slot == &"rage":
				fp = rage_pos
				fr = RAGE_RADIUS
			draw_arc(fp, fr + (1.0 - t) * fr * 0.55, 0.0, TAU, 40,
				Color(_flash_color, t * 0.85), 3.5, true)

	func _draw_jump() -> void:
		var lit := pressed_buttons.has(&"jump")
		var r := JUMP_RADIUS * (1.08 if lit else 1.0)
		var alpha := 1.0 if lit else 0.88
		if lit:
			_draw_ring(TouchControls.TEX_PRESSED_RING, jump_pos, r * 1.18, Color(1.0, 1.0, 1.0, 0.92))
		_draw_icon(TouchControls.TEX_JUMP, jump_pos, r, Color(1.0, 1.0, 1.0, alpha))
		_draw_caption(jump_pos + Vector2(0.0, JUMP_RADIUS + 18.0), "Lompat", Color("#ffdc82"), 15)

	func _draw_smart() -> void:
		var lit := pressed_buttons.has(&"smart")
		var r := SMART_RADIUS * (1.08 if lit else 1.0)
		var alpha := 1.0 if lit else 0.88
		var pulse := 0.5 + 0.5 * sin(_pulse_time * 5.0)
		if smart_kind in [&"heal_spit_ready", &"heal_dash_ready"]:
			_draw_ring(TouchControls.TEX_CHARGE_RING, smart_pos, r * (1.14 + pulse * 0.08),
				Color(0.58, 1.0, 0.75, 0.62 + pulse * 0.32))
		elif smart_kind == &"healing":
			_draw_ring(TouchControls.TEX_CHARGE_RING, smart_pos, r * (1.20 + pulse * 0.06),
				Color(0.65, 1.0, 0.82, 0.95))
		if lit:
			_draw_ring(TouchControls.TEX_PRESSED_RING, smart_pos, r * 1.18, Color(1.0, 1.0, 1.0, 0.90))
		match smart_kind:
			&"spit":
				_draw_icon(TouchControls.TEX_INTERACT, smart_pos, r, Color(0.65, 1.0, 0.78, alpha))
				_draw_caption(smart_pos + Vector2(0.0, SMART_RADIUS + 18.0), "Ludah", Color("#7af5c7"), 14)
			&"heal_spit_ready":
				_draw_icon(TouchControls.TEX_INTERACT, smart_pos, r, Color(0.72, 1.0, 0.82, alpha))
				_draw_caption(smart_pos + Vector2(0.0, SMART_RADIUS + 18.0), "Ludah · Tahan Pulih", Color("#9affc7"), 13)
			&"heal_dash_ready":
				_draw_icon(TouchControls.TEX_ABILITY, smart_pos, r, Color(0.78, 1.0, 0.86, alpha))
				_draw_caption(smart_pos + Vector2(0.0, SMART_RADIUS + 18.0), "Dash · Tahan Pulih", Color("#9affc7"), 13)
			&"healing":
				_draw_icon(TouchControls.TEX_ABILITY, smart_pos, r, Color(0.72, 1.0, 0.84, 1.0))
				_draw_caption(smart_pos + Vector2(0.0, SMART_RADIUS + 18.0), "Pulih...", Color("#9affc7"), 14)
			_:
				_draw_icon(TouchControls.TEX_ABILITY, smart_pos, r, Color(1.0, 1.0, 1.0, alpha))
				_draw_caption(smart_pos + Vector2(0.0, SMART_RADIUS + 18.0), "Dash", Color("#d6c8f5"), 14)

	func _draw_rage() -> void:
		var lit := pressed_buttons.has(&"rage")
		var r := RAGE_RADIUS * (1.08 if lit else 1.0)
		var alpha := 1.0 if lit else 0.92
		var pulse := 0.5 + 0.5 * sin(_pulse_time * 5.5)
		_draw_ring(TouchControls.TEX_CHARGE_RING, rage_pos, r * (1.14 + pulse * 0.08),
			Color(1.0, 0.52, 0.42, 0.55 + pulse * 0.35))
		if lit:
			_draw_ring(TouchControls.TEX_PRESSED_RING, rage_pos, r * 1.18, Color(1.0, 0.85, 0.8, 0.92))
		_draw_icon(TouchControls.TEX_ABILITY, rage_pos, r, Color(1.4, 0.5, 0.52, alpha))
		var ps := r * 1.48
		var prect := Rect2(rage_pos - Vector2(ps * 0.5, ps * 0.52), Vector2(ps, ps))
		draw_texture_rect(TouchControls.RAGE_PORTRAIT, prect, false, Color(1.0, 1.0, 1.0, alpha))
		_draw_caption(rage_pos + Vector2(0.0, RAGE_RADIUS + 16.0), "Marah!", Color("#ff998a"), 14)

	func _draw_icon(tex: Texture2D, pos: Vector2, r: float, tint: Color) -> void:
		draw_texture_rect(tex, Rect2(pos - Vector2(r, r), Vector2(r * 2.0, r * 2.0)), false, tint)

	func _draw_ring(tex: Texture2D, pos: Vector2, r: float, tint: Color) -> void:
		draw_texture_rect(tex, Rect2(pos - Vector2(r, r), Vector2(r * 2.0, r * 2.0)), false, tint)

	func _draw_caption(pos: Vector2, text: String, color: Color, font_size: int) -> void:
		var w := 180.0
		var origin := Vector2(pos.x - w * 0.5, pos.y)
		draw_string_outline(TouchControls.FONT, origin, text, HORIZONTAL_ALIGNMENT_CENTER, w, font_size, 5, LABEL_OUTLINE)
		draw_string(TouchControls.FONT, origin, text, HORIZONTAL_ALIGNMENT_CENTER, w, font_size, color)
