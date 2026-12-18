extends Node
## Autoload: status run (nyawa, skor, checkpoint) dan registrasi input action.

signal health_changed(health: int, max_health: int)
signal spirit_changed(spirit: int)
signal sukma_changed(sukma: int)
signal score_changed(score: int)
signal checkpoint_reached(position: Vector2)

const MAX_HEALTH := 3
## Sukma: energi pemulihan nyawa (diisi dari serangan stomp/dash ke musuh).
const MAX_SUKMA := 100
const STOMP_SUKMA_GAIN := 25
const HEAL_SUKMA_COST := 33
## Spirit Energy: dipakai untuk skill Ludah Pocong dan Mode Marah.
const SPIT_SPIRIT_COST := 1
const RAGE_SPIRIT_COST := 10

var max_health := MAX_HEALTH
var health := MAX_HEALTH
var spirit := 0
var sukma := 0
var score := 0
var checkpoint_position := Vector2.ZERO
var has_checkpoint := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()


func reset_run() -> void:
	health = max_health
	spirit = 0
	sukma = 0
	score = 0
	has_checkpoint = false
	health_changed.emit(health, max_health)
	spirit_changed.emit(spirit)
	sukma_changed.emit(sukma)
	score_changed.emit(score)


## Kembalikan true jika Poci masih hidup setelah damage.
func damage(amount: int = 1) -> bool:
	health = maxi(health - amount, 0)
	health_changed.emit(health, max_health)
	return health > 0


func heal(amount: int = 1) -> void:
	health = mini(health + amount, max_health)
	health_changed.emit(health, max_health)


func restore_health() -> void:
	health = max_health
	health_changed.emit(health, max_health)


func add_spirit(amount: int = 1) -> void:
	spirit += amount
	spirit_changed.emit(spirit)
	add_score(10 * amount)


## Kurangi Spirit (dipakai Tuyul Pencuri). Mengembalikan jumlah yang benar-benar terambil.
func steal_spirit(amount: int) -> int:
	var taken := mini(spirit, amount)
	if taken <= 0:
		return 0
	spirit -= taken
	spirit_changed.emit(spirit)
	return taken


## Kurangi Spirit Energy hanya jika cukup. Kembalikan true jika biaya terbayar.
func spend_spirit(amount: int) -> bool:
	if spirit < amount:
		return false
	spirit -= amount
	spirit_changed.emit(spirit)
	return true


## Isi Sukma dari serangan yang mengenai musuh (stomp/dash), sampai kapasitas.
func add_sukma(amount: int) -> void:
	var new_sukma := mini(sukma + amount, MAX_SUKMA)
	if new_sukma == sukma:
		return
	sukma = new_sukma
	sukma_changed.emit(sukma)


## Kurangi Sukma hanya jika cukup. Kembalikan true jika biaya terbayar.
func spend_sukma(amount: int) -> bool:
	if sukma < amount:
		return false
	sukma -= amount
	sukma_changed.emit(sukma)
	return true


## Kuota tembakan Ludah Pocong yang tersedia dari Spirit Energy saat ini.
func get_spit_quota() -> int:
	return spirit / SPIT_SPIRIT_COST


## Kuota pemulihan hati yang tersedia dari Sukma saat ini.
func get_heal_quota() -> int:
	return sukma / HEAL_SUKMA_COST


func add_score(amount: int) -> void:
	score += amount
	score_changed.emit(score)


func set_checkpoint(pos: Vector2) -> void:
	checkpoint_position = pos
	has_checkpoint = true
	checkpoint_reached.emit(pos)


func get_respawn_position(default_pos: Vector2) -> Vector2:
	return checkpoint_position if has_checkpoint else default_pos


# ---------------------------------------------------------------- input ----

func _setup_input() -> void:
	_add_action("move_left", [KEY_A, KEY_LEFT], [JOY_BUTTON_DPAD_LEFT], [[JOY_AXIS_LEFT_X, -1.0]])
	_add_action("move_right", [KEY_D, KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT], [[JOY_AXIS_LEFT_X, 1.0]])
	_add_action("move_down", [KEY_S, KEY_DOWN], [JOY_BUTTON_DPAD_DOWN], [[JOY_AXIS_LEFT_Y, 1.0]])
	_add_action("jump", [KEY_SPACE, KEY_W, KEY_UP, KEY_Z], [JOY_BUTTON_A], [])
	_add_action("dash", [KEY_SHIFT, KEY_X], [JOY_BUTTON_X], [])
	_add_action("spit", [KEY_F, KEY_C, KEY_J], [JOY_BUTTON_B, JOY_BUTTON_Y], [])
	_add_action("rage", [KEY_R], [JOY_BUTTON_RIGHT_SHOULDER], [])


func _add_action(action: StringName, keys: Array, buttons: Array, axes: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action, 0.5)
	for key in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = key
		InputMap.action_add_event(action, ev)
	for button in buttons:
		var ev := InputEventJoypadButton.new()
		ev.button_index = button
		InputMap.action_add_event(action, ev)
	for axis in axes:
		var ev := InputEventJoypadMotion.new()
		ev.axis = axis[0]
		ev.axis_value = axis[1]
		InputMap.action_add_event(action, ev)
