class_name Ps1Material
extends RefCounted
## Converts the StandardMaterial3D materials of an imported GLB into PS1 ShaderMaterials
## (nearest texture filter, per-pixel lighting, vertex snapping). Call once after instancing the scene.

const SHADER: Shader = preload("res://shaders/ps1_spatial.gdshader")
## Warning lights on roofs, by material name: seconds per blink. Bright, because haze lies in front of them.
const BLINK: Dictionary = {"blink_red": 1.8, "blink_slow": 2.9}
const BLINK_STRENGTH := 3.0
## Large walls with thin painted lines, seen from far away or at a flat angle.
const FINE_LINES: Array[String] = ["wall_tile", "floor_tile", "glass_wall"]

## Materials with this name ending have see-through pixels (leaves, wire mesh).
const CUTOUT_SUFFIX := "_cut"


static func apply_to_tree(root: Node) -> void:
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(i)
			if src is StandardMaterial3D:
				mi.set_surface_override_material(i, _convert(src as StandardMaterial3D))


static func _convert(src: StandardMaterial3D) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	if src.albedo_texture != null:
		mat.set_shader_parameter("albedo_tex", src.albedo_texture)
	mat.set_shader_parameter("tint", src.albedo_color)
	if src.emission_enabled:
		mat.set_shader_parameter("emission_strength", 0.45)
	mat.set_shader_parameter("fine_lines", src.resource_name in FINE_LINES)
	mat.set_shader_parameter("cutout", src.resource_name.ends_with(CUTOUT_SUFFIX))
	if BLINK.has(src.resource_name):
		mat.set_shader_parameter("emission_strength", BLINK_STRENGTH)
		mat.set_shader_parameter("blink_seconds", BLINK[src.resource_name])
	return mat
