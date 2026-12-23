// Shared by sprite_add and sprite_mix. One atlas cell per material; particles and MultiMesh cards both work.
// mode 0 faces the camera and rolls by INSTANCE_CUSTOM.x, 1 stretches along the instance's Y axis (sparks), 2 keeps the node's own orientation.
uniform sampler2D atlas : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform int cell = 0;
uniform int cells = 1;             // smoke picks one of this many neighbouring cells per particle
uniform int mode = 0;
uniform float power = 1.0;         // above 1 makes additive sprites bloom
uniform float dissolve = 0.0;      // 1 eats the sprite away with noise as its alpha falls, instead of fading it
uniform vec3 shade : source_color = vec3(1.0);   // colour of the dark side, multiplied into the tint
uniform float roll = 0.0;
uniform vec4 tint = vec4(1.0);     // linear; animated by effect.gd's fade()
varying flat vec2 origin;
varying flat float seed;

void vertex() {
	seed = fract(float(INSTANCE_ID) * .618);
	int c = cell + int(seed * float(cells) * .999);
	origin = vec2(float(c % 4), float(c / 4)) * .25;
	if (mode < 2) {
		vec3 side; vec3 up;
		vec3 view = INV_VIEW_MATRIX[2].xyz;
		vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
		if (mode == 0) {
			float a = INSTANCE_CUSTOM.x + roll; vec3 r = INV_VIEW_MATRIX[0].xyz; vec3 u = INV_VIEW_MATRIX[1].xyz;
			side = r * cos(a) + u * sin(a); up = u * cos(a) - r * sin(a);
		} else {
			up = MODEL_MATRIX[1].xyz / max(size.y, .0001); vec3 s = cross(up, view); float l = length(s); side = s / max(l, .001);
			size.y *= max(l, .15);
			up = normalize(cross(view, side));
		}
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(side * size.x, 0.0), vec4(up * size.y, 0.0), vec4(view, 0.0), MODEL_MATRIX[3]);
	}
}

void fragment() {
	vec4 t = texture(atlas, origin + clamp(UV, .004, .996) * .25);
	float a = t.a * COLOR.a * tint.a;
	if (dissolve > 0.0) {
		float n = texture(noise, UV * .55 + seed * 7.0).r;
		float eaten = smoothstep(1.0 - COLOR.a * tint.a, 1.30 - COLOR.a * tint.a, t.a * .55 + n * .45) * smoothstep(0.0, .12, COLOR.a);
		a = mix(a, t.a * eaten, dissolve);
	}
	ALBEDO = COLOR.rgb * tint.rgb * mix(shade, vec3(1.0), t.r) * power;
	ALPHA = clamp(a, 0.0, 1.0);
}
