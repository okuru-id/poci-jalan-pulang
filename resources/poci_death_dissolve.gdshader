shader_type canvas_item;

uniform float dissolve : hint_range(0.0, 1.0) = 0.0;

varying vec2 sprite_position;

float hash(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

float cloth_noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 blend = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	float top = mix(hash(cell), hash(cell + vec2(1.0, 0.0)), blend.x);
	float bottom = mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0)), blend.x);
	return mix(top, bottom, blend.y);
}

void vertex() {
	sprite_position = VERTEX;
}

void fragment() {
	float grain = mix(cloth_noise(sprite_position / 6.0), cloth_noise(sprite_position / 23.0), 0.7);
	float lower_cloth = smoothstep(30.0, 110.0, sprite_position.y);
	float field = mix(grain, lower_cloth, 0.38);
	float cutoff = mix(1.12, -0.08, dissolve);
	float edge = smoothstep(cutoff - 0.13, cutoff - 0.03, field);
	vec3 spirit_blue = vec3(0.61, 0.91, 0.98);
	COLOR.rgb = mix(COLOR.rgb, spirit_blue, edge * 0.9);
	COLOR.a *= 1.0 - smoothstep(cutoff - 0.03, cutoff + 0.03, field);
}
