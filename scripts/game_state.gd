extends Node
## Autoload: status run (nyawa, skor, checkpoint) dan registrasi input action.

signal health_changed(health: int, max_health: int)
signal spirit_changed(spirit: int)
signal score_changed(score: int)
signal checkpoint_reached(position: Vector2)

const MAX_HEALTH := 3

var max_health := MAX_HEALTH
var health := MAX_HEALTH
var spirit := 0
var score := 0
var checkpoint_position := Vector2.ZERO
var has_checkpoint := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_input()


func reset_run() -> void:
	health = max_health
	spirit = 0
	score = 0
	has_checkpoint = false
	health_changed.emit(health, max_health)
	spirit_changed.emit(spirit)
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
	_add_action("jump", [KEY_SPACE, KEY_W, KEY_UP, KEY_Z], [JOY_BUTTON_A], [])
	_add_action("dash", [KEY_SHIFT, KEY_X], [JOY_BUTTON_X], [])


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
