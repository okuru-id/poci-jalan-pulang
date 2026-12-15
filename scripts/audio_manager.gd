extends Node
## Autoload: pemutar musik, ambient loop, dan SFX (pool player).

const SFX_POOL_SIZE := 12

var _sfx_players: Array[AudioStreamPlayer] = []
var _music := AudioStreamPlayer.new()
var _ambient := AudioStreamPlayer.new()
var _cache := {}
var _next_sfx := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_music)
	add_child(_ambient)
	for i in SFX_POOL_SIZE:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_sfx_players.append(p)


func _exit_tree() -> void:
	_music.stop()
	_music.stream = null
	_ambient.stop()
	_ambient.stream = null
	for p in _sfx_players:
		p.stop()
		p.stream = null
	_cache.clear()


func play_sfx(path: String, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	var stream := _get_stream(path)
	if stream == null:
		return
	var p := _sfx_players[_next_sfx]
	_next_sfx = (_next_sfx + 1) % SFX_POOL_SIZE
	p.stream = stream
	p.volume_db = volume_db
	p.pitch_scale = pitch
	p.play()


func play_music(path: String, volume_db: float = -8.0) -> void:
	_play_loop(_music, path, volume_db)


func play_ambient(path: String, volume_db: float = -16.0) -> void:
	_play_loop(_ambient, path, volume_db)


func stop_music() -> void:
	_music.stop()


func _play_loop(player: AudioStreamPlayer, path: String, volume_db: float) -> void:
	var stream := _get_stream(path)
	if stream == null:
		return
	if "loop" in stream:
		stream.set("loop", true)
	if player.stream == stream and player.playing:
		return
	player.stream = stream
	player.volume_db = volume_db
	player.play()


func _get_stream(path: String) -> AudioStream:
	if _cache.has(path):
		return _cache[path]
	if not ResourceLoader.exists(path):
		push_warning("Audio tidak ditemukan: %s" % path)
		return null
	var stream := load(path) as AudioStream
	_cache[path] = stream
	return stream
