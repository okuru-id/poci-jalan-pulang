class_name HealRing
extends Node2D
## Cincin progres pemulihan Sukma di atas Poci selagi tombol
## ability ditahan di tanah. Ditempatkan di world dan mengikuti pemain.

const TRACK := preload("res://assets/ui/hud/ui_sukma_heal_ring_track.png")
const FILL := preload("res://assets/ui/hud/ui_sukma_heal_ring_fill.png")

var _gauge: TextureProgressBar
var progress := 0.0:
	set(value):
		progress = clampf(value, 0.0, 1.0)
		if is_instance_valid(_gauge):
			_gauge.value = progress
			visible = progress > 0.0


func _ready() -> void:
	z_index = 5
	_gauge = TextureProgressBar.new()
	_gauge.texture_under = TRACK
	_gauge.texture_progress = FILL
	_gauge.fill_mode = TextureProgressBar.FILL_CLOCKWISE
	_gauge.step = 0.0
	_gauge.max_value = 1.0
	_gauge.position = -TRACK.get_size() * 0.5
	_gauge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_gauge)
	_gauge.value = progress
	visible = progress > 0.0
