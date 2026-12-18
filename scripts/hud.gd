class_name Hud
extends CanvasLayer
## HUD: hati nyawa, meter Sukma di bawah hati, counter spirit energy,
## skor, dan pesan tengah layar. HealRing mengikuti Poci di world.

const HEART_FULL := "res://assets/ui/hud/ui_icon_heart_full.png"
const HEART_EMPTY := "res://assets/ui/hud/ui_icon_heart_empty.png"
const SPIRIT_ICON := "res://assets/ui/hud/ui_icon_spirit_energy.png"
const COUNTER_BG := "res://assets/ui/hud/ui_hud_counter_bg.png"
const SUKMA_TRACK := preload("res://assets/ui/hud/ui_sukma_meter_track.png")
const SUKMA_FILL := preload("res://assets/ui/hud/ui_sukma_meter_fill.png")
const SUKMA_COST_MARKER := preload("res://assets/ui/hud/ui_sukma_cost_marker.png")
const FONT := "res://assets/fonts/fredoka_variable.ttf"
const HEART_SIZE := 46.0

var _hearts: Array[TextureRect] = []
var _heart_full: Texture2D
var _heart_empty: Texture2D
var _hearts_box: HBoxContainer
var _sukma_meter: TextureProgressBar
var _sukma_label: Label
var _rage_label: Label
var _counter: Control
var _spirit_label: Label
var _score_label: Label
var _message: Label
var _font: Font


func _ready() -> void:
	layer = 10
	_font = load(FONT) as Font
	_heart_full = load(HEART_FULL)
	_heart_empty = load(HEART_EMPTY)

	_hearts_box = HBoxContainer.new()
	_hearts_box.add_theme_constant_override("separation", 4)
	_hearts_box.position = Vector2(24.0, 18.0)
	add_child(_hearts_box)
	for i in GameState.max_health:
		var heart := TextureRect.new()
		heart.custom_minimum_size = Vector2.ONE * HEART_SIZE
		heart.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		heart.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		heart.texture = _heart_full
		_hearts_box.add_child(heart)
		_hearts.append(heart)

	_build_sukma_meter()

	_counter = Control.new()
	_counter.size = Vector2(192.0, 67.0)
	add_child(_counter)
	var bg := TextureRect.new()
	bg.texture = load(COUNTER_BG)
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.size = _counter.size
	_counter.add_child(bg)
	var icon := TextureRect.new()
	icon.texture = load(SPIRIT_ICON)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.position = Vector2(14.0, 10.0)
	icon.size = Vector2(46.0, 46.0)
	_counter.add_child(icon)
	_spirit_label = _make_label(30)
	_spirit_label.position = Vector2(70.0, 12.0)
	_spirit_label.size = Vector2(110.0, 44.0)
	_counter.add_child(_spirit_label)

	_score_label = _make_label(22)
	_score_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_counter.add_child(_score_label)
	_score_label.position = Vector2(0.0, 72.0)
	_score_label.size = Vector2(192.0, 30.0)

	_message = _make_label(44)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_message.modulate.a = 0.0
	add_child(_message)

	GameState.health_changed.connect(_on_health_changed)
	GameState.spirit_changed.connect(_on_spirit_changed)
	GameState.sukma_changed.connect(_on_sukma_changed)
	GameState.score_changed.connect(_on_score_changed)
	get_viewport().size_changed.connect(_layout)

	_on_health_changed(GameState.health, GameState.max_health)
	_on_spirit_changed(GameState.spirit)
	_on_sukma_changed(GameState.sukma)
	_on_score_changed(GameState.score)
	_layout()


## Meter Sukma di bawah hati: kapsul cyan + penanda emas biaya pemulihan.
func _build_sukma_meter() -> void:
	var meter_width := float(SUKMA_TRACK.get_width())
	_sukma_meter = TextureProgressBar.new()
	_sukma_meter.texture_under = SUKMA_TRACK
	_sukma_meter.texture_progress = SUKMA_FILL
	_sukma_meter.max_value = GameState.MAX_SUKMA
	_sukma_meter.position = Vector2(24.0, 18.0 + HEART_SIZE + 8.0)
	_sukma_meter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sukma_meter)

	var mark_x := meter_width * float(GameState.HEAL_SUKMA_COST) / float(GameState.MAX_SUKMA)
	var mark := Sprite2D.new()
	mark.texture = SUKMA_COST_MARKER
	mark.position = Vector2(mark_x, SUKMA_TRACK.get_height() * 0.5)
	_sukma_meter.add_child(mark)

	_sukma_label = _make_label(16)
	_sukma_label.position = Vector2(meter_width + 8.0, -3.0)
	_sukma_meter.add_child(_sukma_label)

	_rage_label = _make_label(18)
	_rage_label.position = Vector2(0.0, SUKMA_TRACK.get_height() + 5.0)
	_rage_label.add_theme_color_override("font_color", Color("#ff998a"))
	_rage_label.visible = false
	_sukma_meter.add_child(_rage_label)


func show_rage_seconds(seconds: int) -> void:
	_rage_label.visible = seconds > 0
	if seconds > 0:
		_rage_label.text = "Poci Marah  •  Kebal %d dtk" % seconds


func show_message(text: String, duration: float = 2.0) -> void:
	_message.text = text
	var tween := create_tween()
	tween.tween_property(_message, "modulate:a", 1.0, 0.2)
	tween.tween_interval(duration)
	tween.tween_property(_message, "modulate:a", 0.0, 0.5)


func _make_label(font_size: int) -> Label:
	var label := Label.new()
	label.add_theme_font_override("font", _font)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", Color(1.0, 0.96, 0.82))
	label.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.16))
	label.add_theme_constant_override("outline_size", 6)
	return label


func _layout() -> void:
	var size := get_viewport().get_visible_rect().size
	_counter.position = Vector2(size.x - _counter.size.x - 24.0, 16.0)
	_message.position = Vector2(60.0, size.y * 0.26)
	_message.size = Vector2(size.x - 120.0, 130.0)


func _on_health_changed(health: int, _max_health: int) -> void:
	for i in _hearts.size():
		_hearts[i].texture = _heart_full if i < health else _heart_empty


func _on_spirit_changed(spirit: int) -> void:
	_spirit_label.text = "x %d" % spirit


func _on_sukma_changed(sukma: int) -> void:
	if is_instance_valid(_sukma_meter):
		_sukma_meter.value = sukma
	if is_instance_valid(_sukma_label):
		_sukma_label.text = "Sukma %d  •  Pulih x%d" % [sukma, GameState.get_heal_quota()]


func _on_score_changed(score: int) -> void:
	_score_label.text = "Skor %05d" % score
