shader_type canvas_item;
render_mode unshaded;

void fragment() {
	// Tepi kabut mengikuti latar gua agar tidak bergeser saat kamera naik turun.
	float mist = 0.011 * sin(UV.x * 43.0) + 0.005 * sin(UV.x * 113.0);
	COLOR.a *= smoothstep(0.018 + mist, 0.15 + mist, UV.y);
}
