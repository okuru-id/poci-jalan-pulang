class_name PlayerConfig
extends Resource
## Parameter gerak Poci. Ubah lewat Inspector atau duplikat resource ini.

@export_group("Movement")
@export var move_speed := 220.0
@export var acceleration := 1600.0
@export var friction := 1800.0
@export_range(0.0, 1.0) var air_control := 0.85

@export_group("Jump")
@export var jump_velocity := -460.0
@export var double_jump_velocity := -430.0
@export var max_air_jumps := 1
@export var gravity := 1200.0
@export var max_fall_speed := 900.0
@export var coyote_time := 0.12
@export var jump_buffer_time := 0.15
@export_range(0.0, 1.0) var jump_cut_multiplier := 0.5
@export var land_time := 0.1
@export var hard_land_speed := 350.0

@export_group("Ghost Dash")
@export var dash_enabled := true
@export var dash_speed := 520.0
@export var dash_time := 0.18
@export var dash_cooldown := 0.8

@export_group("Poci Pogo")
@export var pogo_bounce_velocity := -560.0
@export var pogo_strong_velocity := -740.0

@export_group("Pemulihan Sukma")
## Tahan tombol ability di tanah selama ini untuk memulihkan satu hati.
@export var heal_hold_time := 0.6

@export_group("Damage")
@export var hurt_time := 0.35
@export var invulnerability_time := 1.0
@export var knockback := Vector2(180.0, -260.0)
@export var stomp_bounce := -380.0
@export var dead_time := 1.4
@export var respawn_time := 0.9
@export var respawn_invulnerability := 1.5
@export var kill_y := 900.0
