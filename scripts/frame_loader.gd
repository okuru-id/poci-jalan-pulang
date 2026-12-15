class_name FrameLoader
extends RefCounted
## Helper membangun SpriteFrames dari PNG bernomor: <prefix>_01.png, <prefix>_02.png, ...


static func new_frames() -> SpriteFrames:
	var frames := SpriteFrames.new()
	if frames.has_animation(&"default"):
		frames.remove_animation(&"default")
	return frames


## Tambahkan animasi dari file bernomor. Mengembalikan jumlah frame yang termuat.
static func add_anim(frames: SpriteFrames, anim: StringName, prefix: String, fps: float, loop: bool) -> int:
	frames.add_animation(anim)
	frames.set_animation_speed(anim, fps)
	frames.set_animation_loop(anim, loop)
	var i := 1
	while true:
		var path := "%s_%02d.png" % [prefix, i]
		if not ResourceLoader.exists(path):
			break
		frames.add_frame(anim, load(path))
		i += 1
	if i == 1:
		push_warning("Frame animasi tidak ditemukan: %s_01.png" % prefix)
	return i - 1


## Animasi satu frame dari satu file.
static func add_single(frames: SpriteFrames, anim: StringName, path: String) -> void:
	frames.add_animation(anim)
	frames.set_animation_loop(anim, true)
	if ResourceLoader.exists(path):
		frames.add_frame(anim, load(path))
	else:
		push_warning("Texture tidak ditemukan: %s" % path)
