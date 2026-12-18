shader_type canvas_item;
render_mode unshaded;

// Jarak dari punggung ke ujung api, dalam piksel dunia.
uniform float elapsed;
uniform float motion : hint_range(0.0, 1.0);

float flame(vec2 p, float reach, float height, float rise, float radius, float phase) {
	float t = elapsed * 10.0 + phase;
	float u = p.x / (reach + 4.0 * sin(t * 0.78));
	float wave = sin(11.0 * u - t) + 0.36 * sin(17.0 * u - 1.3 * t);
	float axis = height - rise * u * u + wave * (1.5 + 3.0 * u);
	float width = radius * (1.0 - u) * (1.0 + 0.2 * sin(14.0 * u - t));
	return width - abs(p.y - axis) - 70.0 * max(0.0, u - 1.0);
}

void fragment() {
	vec2 p = vec2(1.0 - UV.x, UV.y - 0.5) * vec2(120.0, 112.0);
	float reach = mix(51.0, 86.0, motion);
	float lift = mix(1.0, 0.56, motion);
	float edge = flame(p, reach * 0.84, -8.0, 27.0 * lift, 10.0, 2.1);
	edge = max(edge, flame(p, reach, 4.0, 24.0 * lift, 11.0, 0.0));
	edge = max(edge, flame(p, reach * 0.75, 15.0, 17.0 * lift, 8.5, 4.6));
	float glow = 0.32 * exp(-max(-edge, 0.0) * 0.28);
	float alpha = max(glow, smoothstep(-0.65, 0.65, edge));
	vec3 fire = mix(vec3(0.96, 0.025, 0.105), vec3(1.0, 0.30, 0.055), smoothstep(1.1, 2.6, edge));
	fire = mix(fire, vec3(1.0, 0.86, 0.34), smoothstep(3.5, 6.5, edge));

	// Percikan kecil lepas dari ujung api dan naik sambil meredup.
	for (int i = 0; i < 9; i++) {
		float seed = float(i);
		float age = fract(elapsed * (1.2 + 0.35 * sin(seed)) + seed * 0.618);
		vec2 pos = vec2(reach * (0.36 + 0.54 * age) + 22.0 * age,
			15.0 * sin(4.0 * seed) - 33.0 * age + 3.0 * sin(seed + age * 8.0));
		vec2 q = p - pos;
		q.y += 0.56 * q.x;
		float spark = 1.0 - smoothstep(0.45, 1.65, length(q * vec2(0.5, 1.0)));
		spark *= sin(age * PI);
		fire = mix(fire, vec3(1.0, 0.68, 0.16), spark);
		alpha = max(alpha, spark);
	}
	alpha *= smoothstep(0.0, 7.0, p.x) * (1.0 - smoothstep(reach, reach + 24.0, p.x));
	COLOR = vec4(fire, alpha * COLOR.a);
}
