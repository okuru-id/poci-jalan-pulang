class_name VfxOnce
extends AnimatedSprite2D
## Efek sekali main dari PNG bernomor `<prefix>_01.png`, `_02.png`, ... lalu hilang sendiri.

## Buat efek di posisi world. Mengembalikan null jika frame tidak ditemukan.
static func spawn(parent: Node2D, prefix: String, world_pos: Vector2, anim_scale: float = 1.0, \
		fps: float = 24.0, flip: bool = false) -> VfxOnce:
	if parent == null or not is_instance_valid(parent):
		return null
	if not ResourceLoader.exists(prefix + "_01.png"):
		return null
	var frames := FrameLoader.new_frames()
	if FrameLoader.add_anim(frames, &"play", prefix, fps, false) == 0:
		return null
	var vfx := VfxOnce.new()
	vfx.sprite_frames = frames
	vfx.scale = Vector2.ONE * anim_scale
	vfx.flip_h = flip
	vfx.z_index = 4
	vfx.position = world_pos
	parent.add_child(vfx)
	vfx.play(&"play")
	vfx.animation_finished.connect(vfx.queue_free)
	return vfx
