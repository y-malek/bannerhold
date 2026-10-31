// Team slot recolour (docs/art/ART_BIBLE.md 4.4, 18.3).
// Sprites mark team-slot pixels with alpha 252 (dark), 253 (mid) or 254 (light), painted in the
// team A ramp. This shader replaces them with the active team's ramp from palette_lut.png
// (row 0 master palette, row 1 team A, row 2 team B). Textures must import as Lossless with
// mipmaps off: any compression destroys the alpha code.
shader_type canvas_item;

uniform sampler2D team_lut : filter_nearest;
uniform int team = 1;        // 1 = team A (ally), 2 = team B (enemy)
uniform float flash = 0.0;   // hit flash: 1.0 for 2 frames, else 0.0

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	int a = int(round(c.a * 255.0));
	if (a >= 252 && a <= 254) {
		c = vec4(texelFetch(team_lut, ivec2(a - 252, team), 0).rgb, 1.0);
	}
	COLOR = vec4(mix(c.rgb, vec3(1.0), flash), c.a);
}
