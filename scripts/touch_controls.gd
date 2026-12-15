class_name TouchControls
extends CanvasLayer
## Tombol multi-touch dan petunjuk keyboard di PC memakai aksi yang sama.
## Pakai --touch untuk tata letak sentuh di desktop.

const DIR := "res://assets/ui/controls/"
const FONT := preload("res://assets/fonts/fredoka_variable.ttf")
const BUTTON_SCALE := 0.85
const PC_SIZE := 72.0
const MARGIN := 36.0

var _touch_layout: bool
var _buttons: Array[TouchScreenButton] = []
var _left: TouchScreenButton
var _right: TouchScreenButton
var _jump: TouchScreenButton
var _dash: TouchScreenButton
var _spit: TouchScreenButton
var _rage: TouchScreenButton


func _ready() -> void:
	layer = 9
	_touch_layout = DisplayServer.is_touchscreen_available() \
		or OS.has_feature("mobile") \
		or "--touch" in OS.get_cmdline_user_args()
	_left = _make_button("ui_ctrl_left.png", "move_left")
	_right = _make_button("ui_ctrl_right.png", "move_right")
	_jump = _make_button("ui_ctrl_jump.png", "jump")
	_dash = _make_button("ui_ctrl_ability.png", "dash")
	_spit = _make_button("ui_ctrl_interact.png", "spit")
	_spit.self_modulate = Color(0.65, 1.0, 0.78, 0.75)
	_rage = _make_button("ui_ctrl_ability.png", "rage")
	_rage.self_modulate = Color(1.4, 0.5, 0.52, 0.75)
	var portrait := Sprite2D.new()
	portrait.texture = Player.RAGE_SHEET
	portrait.region_enabled = true
	portrait.region_rect = Rect2(77, 42, 112, 112)
	portrait.position = Vector2(80.0, 78.0)
	_rage.add_child(portrait)
	GameState.sukma_changed.connect(_on_sukma_changed)
	_on_sukma_changed(GameState.sukma)
	var cost := "%d Sukma" % GameState.RAGE_SUKMA_COST
	if not OS.has_feature("mobile"):
		_add_badge(_left, "A / ←")
		_add_badge(_right, "D / →")
		_add_badge(_jump, "Spasi / W", "Turun · S + Spasi")
		_add_badge(_dash, "Shift / X", "Dash · tahan untuk pulih")
		_add_badge(_spit, "F / C", "Ludah Pocong")
		_add_badge(_rage, "R", "Marah · " + cost)
	else:
		_add_badge(_rage, cost)
	get_viewport().size_changed.connect(_layout)
	_layout()


func _on_sukma_changed(sukma: int) -> void:
	_rage.modulate.a = 1.0 if sukma >= GameState.RAGE_SUKMA_COST else 0.55


func _make_button(file: String, action: String) -> TouchScreenButton:
	var button := TouchScreenButton.new()
	button.texture_normal = load(DIR + file)
	button.action = action
	var factor := BUTTON_SCALE if _touch_layout else PC_SIZE / button.texture_normal.get_width()
	button.scale = Vector2.ONE * factor
	button.self_modulate.a = 0.75
	_buttons.append(button)
	add_child(button)
	return button


func _process(_delta: float) -> void:
	for button in _buttons:
		var alpha := 1.0 if Input.is_action_pressed(button.action) else 0.75
		if button.self_modulate.a != alpha:
			button.self_modulate.a = alpha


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
	# Jaga ukuran teks tetap sama pada tombol PC dan layar sentuh.
	label.scale = Vector2.ONE / button.scale.x
	button.add_child(label)
	return label


func _layout() -> void:
	var size := get_viewport().get_visible_rect().size
	if not _touch_layout:
		var y := size.y - PC_SIZE - 44.0
		_left.position = Vector2(24.0, y)
		_right.position = Vector2(24.0 + PC_SIZE + 12.0, y)
		_jump.position = Vector2(size.x - PC_SIZE - 44.0, y)
		_dash.position = _jump.position - Vector2(148.0, 0.0)
		_spit.position = _dash.position - Vector2(148.0, 0.0)
		_rage.position = _spit.position - Vector2(128.0, 0.0)
		return

	var cell := 160.0 * BUTTON_SCALE
	var badge_space := 0.0 if OS.has_feature("mobile") else 32.0
	var bottom := size.y - MARGIN - cell - badge_space
	_left.position = Vector2(MARGIN, bottom)
	_right.position = Vector2(MARGIN + cell + 20.0, bottom)
	_jump.position = Vector2(size.x - MARGIN - cell, bottom)
	_dash.position = Vector2(size.x - MARGIN - cell * 2.0 - 20.0, bottom + 20.0)
	_spit.position = Vector2(size.x - MARGIN - cell, bottom - cell - 16.0 - badge_space)
	_rage.position = Vector2(_dash.position.x, _spit.position.y)
