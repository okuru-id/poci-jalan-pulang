class_name TouchControls
extends CanvasLayer
## Kontrol mobile multi-touch: kiri, kanan, lompat, dash.
## TouchScreenButton memicu InputMap action langsung, jadi kiri+lompat bisa bersamaan.
## Tampil otomatis di perangkat sentuh, atau paksa di desktop: godot -- --touch

const DIR := "res://assets/ui/controls/"
const BUTTON_SCALE := 0.85
const MARGIN := 36.0

var _left: TouchScreenButton
var _right: TouchScreenButton
var _jump: TouchScreenButton
var _dash: TouchScreenButton


func _ready() -> void:
	layer = 9
	var enabled := DisplayServer.is_touchscreen_available() \
		or OS.has_feature("mobile") \
		or "--touch" in OS.get_cmdline_user_args()
	visible = enabled
	if not enabled:
		return
	_left = _make_button("ui_ctrl_left.png", "move_left")
	_right = _make_button("ui_ctrl_right.png", "move_right")
	_jump = _make_button("ui_ctrl_jump.png", "jump")
	_dash = _make_button("ui_ctrl_ability.png", "dash")
	get_viewport().size_changed.connect(_layout)
	_layout()


func _make_button(file: String, action: String) -> TouchScreenButton:
	var button := TouchScreenButton.new()
	button.texture_normal = load(DIR + file)
	button.action = action
	button.scale = Vector2.ONE * BUTTON_SCALE
	button.modulate.a = 0.75
	button.pressed.connect(func() -> void: button.modulate.a = 1.0)
	button.released.connect(func() -> void: button.modulate.a = 0.75)
	add_child(button)
	return button


func _layout() -> void:
	var size := get_viewport().get_visible_rect().size
	var cell := 160.0 * BUTTON_SCALE
	var bottom := size.y - MARGIN - cell
	_left.position = Vector2(MARGIN, bottom)
	_right.position = Vector2(MARGIN + cell + 20.0, bottom)
	_jump.position = Vector2(size.x - MARGIN - cell, bottom)
	_dash.position = Vector2(size.x - MARGIN - cell * 2.0 - 20.0, bottom + 20.0)
