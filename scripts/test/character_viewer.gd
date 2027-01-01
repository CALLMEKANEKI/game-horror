class_name CharacterViewer
extends Node3D
## Shows one character with its animations. Development scene: reads keys directly instead of the input map.
## The ground moves under the feet at the speed the walk was made for, so sliding feet are easy to see.

## m/s at playback speed 1. Same number as WALK_SPEED in blender/scripts/characters.py.
const WALK_SPEED := 1.15
const SPEED_STEP := 0.25
const SPEED_MAX := 3.0
const TURN_SPEED := 1.8
const DRAG_SENSITIVITY := 0.008
const FADE_SECONDS := 0.2
const FLOOR_SIZE := 16.0
const FLOOR_TILE := 2.0
const SHADER: Shader = preload("res://shaders/ps1_spatial.gdshader")
const FLOOR_TEXTURE: Texture2D = preload("res://assets/textures/l03_kaine_apartment/floor_oak.png")

@export var character: PackedScene = preload("res://assets/models/body_sample.glb")

## Playback speed, 0 = frozen.
var speed: float = 1.0

var player: AnimationPlayer
var camera: Camera3D

var _floor: MeshInstance3D
var _label: Label
var _names: PackedStringArray
var _yaw: float = 0.6
var _pitch: float = 0.08
var _distance: float = 1.9


func _ready() -> void:
	var model := character.instantiate() as Node3D
	add_child(model)
	Ps1Material.apply_to_tree(model)
	player = model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	_names = player.get_animation_list()

	_build_room()
	camera = Camera3D.new()
	add_child(camera)
	_place_camera()
	add_child(Ps1Hud.new())
	_build_label()
	play(0)


func play(index: int) -> void:
	if index < _names.size():
		player.play(_names[index], FADE_SECONDS)


func _process(delta: float) -> void:
	player.speed_scale = speed
	var turn := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
	if turn != 0.0:
		_yaw += turn * TURN_SPEED * delta
		_place_camera()
	if player.current_animation == "walk":
		_floor.position.z = fposmod(_floor.position.z - WALK_SPEED * speed * delta, FLOOR_TILE)
	_label.text = "%s   x%.2f\n%s\nA/D, kéo chuột: xoay   lăn chuột: xa gần\nW/S: tốc độ   Space: dừng/chạy" % [
		player.current_animation, speed, _key_list()]


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_yaw -= event.relative.x * DRAG_SENSITIVITY
		_pitch = clampf(_pitch + event.relative.y * DRAG_SENSITIVITY, -0.1, 1.4)
		_place_camera()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_distance = maxf(_distance * 0.9, 0.6)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_distance = minf(_distance * 1.1, 7.0)
		_place_camera()
	elif event is InputEventKey and event.pressed:
		match event.physical_keycode:
			KEY_W:
				speed = minf(speed + SPEED_STEP, SPEED_MAX)
			KEY_S:
				speed = maxf(speed - SPEED_STEP, 0.0)
			KEY_SPACE:
				speed = 0.0 if speed > 0.0 else 1.0
			_:
				play(event.physical_keycode - KEY_1 if event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9 else _names.size())


func _key_list() -> String:
	var parts: PackedStringArray = []
	for i in _names.size():
		parts.append("%d: %s" % [i + 1, _names[i]])
	return "   ".join(parts)


func _place_camera() -> void:
	var middle := Vector3(0.0, 0.92, 0.0)
	var offset := Vector3(sin(_yaw) * cos(_pitch), sin(_pitch), cos(_yaw) * cos(_pitch)) * _distance
	camera.position = middle + offset
	camera.look_at(middle)


## Ambient and lamp colours of L03, the reference scene.
func _build_room() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.16, 0.16, 0.19)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.34, 0.35, 0.40) * 0.7
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	for lamp: Array in [[Vector3(1.6, 2.9, 1.8), Color(1.0, 0.92, 0.8), 1.8], [Vector3(-2.2, 2.2, -1.6), Color(1.0, 0.8, 0.55), 1.4]]:
		var light := OmniLight3D.new()
		light.position = lamp[0]
		light.light_color = lamp[1]
		light.light_energy = lamp[2]
		light.omni_range = 7.0
		add_child(light)

	var plane := PlaneMesh.new()
	plane.size = Vector2(FLOOR_SIZE, FLOOR_SIZE)
	var arrays := plane.get_mesh_arrays()
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i in uvs.size():
		uvs[i] *= FLOOR_SIZE / FLOOR_TILE
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("albedo_tex", FLOOR_TEXTURE)
	_floor = MeshInstance3D.new()
	_floor.mesh = mesh
	_floor.material_override = mat
	add_child(_floor)


func _build_label() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(8.0, 6.0)
	_label.add_theme_font_size_override("font_size", 12)
	layer.add_child(_label)
