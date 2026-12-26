extends Node3D
## Bootstrap / test scene: a small dark room, the player, PS1 post-process and an interact prompt.
## Replace with real scenes (scenes/ch1_b/...) once the Blender rooms exist.

const PS1_SPATIAL: Shader = preload("res://shaders/ps1_spatial.gdshader")
const PS1_POST: Shader = preload("res://shaders/ps1_post.gdshader")

var _prompt_label: Label


func _ready() -> void:
	_build_environment()
	_build_room(Vector3(6.0, 2.6, 5.0))
	_build_test_interactable()
	var player := Player.new()
	player.position = Vector3(0.0, 0.05, 1.5)
	add_child(player)
	player.prompt_changed.connect(_on_prompt_changed)
	_build_hud()


func _make_material(color: Color) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = PS1_SPATIAL
	mat.set_shader_parameter("tint", color)
	return mat


func _add_box(parent: Node, size: Vector3, pos: Vector3, color: Color) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	var mesh_instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh_instance.mesh = mesh
	mesh_instance.material_override = _make_material(color)
	body.add_child(mesh_instance)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	parent.add_child(body)
	return body


func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.25, 0.25, 0.3)
	env.fog_enabled = true
	env.fog_light_color = Color(0.03, 0.03, 0.04)
	env.fog_density = 0.08
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


func _build_room(size: Vector3) -> void:
	var room := Node3D.new()
	room.name = "Room"
	add_child(room)
	var t := 0.1
	var wall := Color(0.55, 0.52, 0.45)
	_add_box(room, Vector3(size.x, t, size.z), Vector3(0.0, -t / 2.0, 0.0), Color(0.35, 0.3, 0.25))
	_add_box(room, Vector3(size.x, t, size.z), Vector3(0.0, size.y + t / 2.0, 0.0), Color(0.5, 0.5, 0.48))
	_add_box(room, Vector3(size.x + 2.0 * t, size.y, t), Vector3(0.0, size.y / 2.0, -size.z / 2.0 - t / 2.0), wall)
	_add_box(room, Vector3(size.x + 2.0 * t, size.y, t), Vector3(0.0, size.y / 2.0, size.z / 2.0 + t / 2.0), wall)
	_add_box(room, Vector3(t, size.y, size.z), Vector3(-size.x / 2.0 - t / 2.0, size.y / 2.0, 0.0), wall)
	_add_box(room, Vector3(t, size.y, size.z), Vector3(size.x / 2.0 + t / 2.0, size.y / 2.0, 0.0), wall)
	var light := OmniLight3D.new()
	light.position = Vector3(0.0, size.y - 0.3, 0.0)
	light.omni_range = 7.0
	light.light_energy = 1.2
	light.light_color = Color(1.0, 0.85, 0.6)
	room.add_child(light)


func _build_test_interactable() -> void:
	var item := Interactable.new()
	item.prompt = "[E] Examine"
	item.position = Vector3(-1.5, 0.4, -1.8)
	var size := Vector3(0.6, 0.8, 0.6)
	var mesh_instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh_instance.mesh = mesh
	mesh_instance.material_override = _make_material(Color(0.7, 0.2, 0.2))
	item.add_child(mesh_instance)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	item.add_child(shape)
	item.interacted.connect(_on_test_interacted)
	add_child(item)


func _build_hud() -> void:
	var post_layer := CanvasLayer.new()
	post_layer.layer = 1
	add_child(post_layer)
	var post := ColorRect.new()
	post.set_anchors_preset(Control.PRESET_FULL_RECT)
	post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = PS1_POST
	post.material = mat
	post_layer.add_child(post)

	var ui_layer := CanvasLayer.new()
	ui_layer.layer = 2
	add_child(ui_layer)
	_prompt_label = Label.new()
	_prompt_label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_prompt_label.offset_top = -48.0
	_prompt_label.offset_bottom = -16.0
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ui_layer.add_child(_prompt_label)


func _on_prompt_changed(text: String) -> void:
	_prompt_label.text = text


func _on_test_interacted(_by: Node) -> void:
	GameState.set_flag("tested_interaction")
	print("Interacted with test object. flag tested_interaction = ", GameState.get_flag("tested_interaction"))