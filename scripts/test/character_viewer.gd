class_name CharacterViewer
extends Node3D
## Shows the characters, one at a time, Kaine and Alice side by side, or Alice, Kaine and Beatrice in a row, with their animations. Development scene: reads keys directly instead of the input map.
## The ground moves under the feet at the speed the walk was made for, so sliding feet are easy to see.

## m/s at playback speed 1 for a body of MODEL_HEIGHT; a smaller body takes smaller steps.
## Same numbers as WALK_SPEED and HEIGHT in blender/scripts/characters.py.
const WALK_SPEED := 1.15
const MODEL_HEIGHT := 1.75
## name, model, height in metres. Kaine_A_1, Kaine_B_1 ...: body A, B or C (blender/scripts/body_kit.py) with head 1, 2 ... alice_1, alice_2 ...: the same body with different heads, one file each in blender/scripts/heads/.
const CHARACTERS: Array[Array] = [
	["Kaine_C_1", "res://assets/models/Kaine_C_1.glb", 1.78],
	["Kaine_C_4", "res://assets/models/Kaine_C_4.glb", 1.78],
	["kaine_out", "res://assets/models/kaine_out.glb", 1.78],
	["Kaine_A_1", "res://assets/models/Kaine_A_1.glb", 1.78],
	["Kaine_A_2", "res://assets/models/Kaine_A_2.glb", 1.78],
	["Kaine_A_3", "res://assets/models/Kaine_A_3.glb", 1.78],
	["Kaine_B_1", "res://assets/models/Kaine_B_1.glb", 1.88],
	["Kaine_B_2", "res://assets/models/Kaine_B_2.glb", 1.88],
	["Kaine_B_3", "res://assets/models/Kaine_B_3.glb", 1.88],
	["alice_1", "res://assets/models/alice_1.glb", 1.65],
	["alice_2", "res://assets/models/alice_2.glb", 1.65],
	["alice_3", "res://assets/models/alice_3.glb", 1.65],
	["alice_4", "res://assets/models/alice_4.glb", 1.65],
	["alice_5", "res://assets/models/alice_5.glb", 1.65],
	["beatrice_1", "res://assets/models/beatrice_1.glb", 1.67],
	["beatrice_2", "res://assets/models/beatrice_2.glb", 1.67],
	["alice_diner", "res://assets/models/alice_diner.glb", 1.65],
	["beatrice_young", "res://assets/models/beatrice_young.glb", 1.67],
	["kai_casual", "res://assets/models/kai_casual.glb", 1.80],
	["kai_1", "res://assets/models/kai_1.glb", 1.80],
	["kai_2", "res://assets/models/kai_2.glb", 1.80],
	["kai_3", "res://assets/models/kai_3.glb", 1.80],
	["father", "res://assets/models/father.glb", 1.70],
	["father_past", "res://assets/models/father_past.glb", 1.70],
	["mother", "res://assets/models/mother.glb", 1.57],
	["mother_past", "res://assets/models/mother_past.glb", 1.57],
	["thân mẫu", "res://assets/models/body_sample.glb", 1.75],
]
## Who stands beside the shown character in the side by side view: Alice beside Kaine, Kaine beside everybody else.
const BESIDE_KAINE: Array = ["alice_now", "res://assets/models/alice_now.glb", 1.65]
const BESIDE_OTHERS: Array = ["kaine_home", "res://assets/models/kaine_home.glb", 1.78]
const ROW: Array[Array] = [BESIDE_KAINE, BESIDE_OTHERS, ["beatrice_modest", "res://assets/models/beatrice_modest.glb", 1.67]]
## Metres between neighbours in the row of three.
const ROW_STEP := 0.66
## Metres from the middle to each of the two.
const PAIR_OFFSET := 0.46
const SPEED_STEP := 0.25
const SPEED_MAX := 3.0
const TURN_SPEED := 1.8
const DRAG_SENSITIVITY := 0.008
const FADE_SECONDS := 0.2
const FLOOR_SIZE := 16.0
const FLOOR_TILE := 2.0
const SHADER: Shader = preload("res://shaders/ps1_spatial.gdshader")
const FLOOR_TEXTURE: Texture2D = preload("res://assets/textures/l03_kaine_apartment/floor_oak.png")

## Playback speed, 0 = frozen.
var speed: float = 1.0

var player: AnimationPlayer
var camera: Camera3D

var _index: int = 0
var _model: Node3D
var _pair_view: bool = false
var _row_view: bool = false
## Who else stands there: {who: name, model, height; model: Node3D; player: AnimationPlayer}
var _partners: Array[Dictionary] = []
var _face_view: bool = false
var _floor: MeshInstance3D
var _label: Label
var _names: PackedStringArray
var _yaw: float = 0.6
var _pitch: float = 0.08
var _distance: float = 1.9


func _ready() -> void:
	_build_room()
	camera = Camera3D.new()
	add_child(camera)
	_place_camera()
	add_child(Ps1Hud.new())
	_build_label()
	show_character(0)


func show_character(index: int) -> void:
	var playing: String = player.current_animation if player != null else ""
	if _model != null:
		_model.queue_free()
	_index = index
	_model = _spawn(CHARACTERS[index][1])
	player = _animation_player(_model)
	_names = player.get_animation_list()
	show_pair(_pair_view)
	play(maxi(_names.find(playing), 0))


## Puts the other one of Kaine and Alice beside the shown character, or takes them away again.
func show_pair(on: bool) -> void:
	_pair_view = on
	_row_view = false
	_clear_partners()
	_model.visible = true
	_model.position.x = -PAIR_OFFSET if on else 0.0
	if on:
		_add_partner(_beside(), PAIR_OFFSET)
	_place_camera()


## Alice, Kaine and Beatrice in a row, instead of the shown character.
func show_row(on: bool) -> void:
	show_pair(false)
	_row_view = on
	if on:
		_model.visible = false
		for i in ROW.size():
			_add_partner(ROW[i], (i - 1) * ROW_STEP)
	_place_camera()


func _add_partner(who: Array, x: float) -> void:
	var model := _spawn(who[1])
	model.position.x = x
	var partner := _animation_player(model)
	if player.current_animation != "":
		partner.play(player.current_animation)
	_partners.append({"who": who, "model": model, "player": partner})


func _clear_partners() -> void:
	for partner in _partners:
		(partner["model"] as Node3D).queue_free()
	_partners.clear()


func _beside() -> Array:
	return BESIDE_KAINE if String(CHARACTERS[_index][0]).to_lower().begins_with("kaine") else BESIDE_OTHERS


func _spawn(path: String) -> Node3D:
	var model := (load(path) as PackedScene).instantiate() as Node3D
	Ps1Material.apply_to_tree(model)
	add_child(model)
	return model


func _animation_player(model: Node3D) -> AnimationPlayer:
	return model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer


func walk_speed() -> float:
	return WALK_SPEED * float(CHARACTERS[_index][2]) / MODEL_HEIGHT


func play(index: int) -> void:
	if index < _names.size():
		player.play(_names[index], FADE_SECONDS)
		for partner in _partners:
			(partner["player"] as AnimationPlayer).play(_names[index], FADE_SECONDS)


func _process(delta: float) -> void:
	player.speed_scale = speed
	for partner in _partners:
		(partner["player"] as AnimationPlayer).speed_scale = speed * float(CHARACTERS[_index][2]) / float(partner["who"][2])	# one floor for both: shorter legs step faster
	var turn := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
	if turn != 0.0:
		_yaw += turn * TURN_SPEED * delta
		_place_camera()
	if player.current_animation == "walk":
		_floor.position.z = fposmod(_floor.position.z - walk_speed() * speed * delta, FLOOR_TILE)
	_label.text = "%s   %s   x%.2f\nC: đổi nhân vật   %s   F: cận mặt   B: Kaine cạnh Alice   T: cả ba\nA/D, kéo chuột: xoay   lăn chuột: xa gần\nW/S: tốc độ   Space: dừng/chạy" % [
		_title(), player.current_animation, speed, _key_list()]


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_yaw -= event.relative.x * DRAG_SENSITIVITY
		_pitch = clampf(_pitch + event.relative.y * DRAG_SENSITIVITY, -0.1, 1.4)
		_place_camera()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_distance = maxf(_distance * 0.9, 0.35)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_distance = minf(_distance * 1.1, 7.0)
		_place_camera()
	elif event is InputEventKey and event.pressed:
		match event.physical_keycode:
			KEY_C:
				show_character((_index + 1) % CHARACTERS.size())
			KEY_F:
				_face_view = not _face_view
				_distance = 0.6 if _face_view else 1.9
				_place_camera()
			KEY_B:
				show_pair(not _pair_view)
			KEY_T:
				show_row(not _row_view)
			KEY_W:
				speed = minf(speed + SPEED_STEP, SPEED_MAX)
			KEY_S:
				speed = maxf(speed - SPEED_STEP, 0.0)
			KEY_SPACE:
				speed = 0.0 if speed > 0.0 else 1.0
			_:
				play(event.physical_keycode - KEY_1 if event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9 else _names.size())


func _title() -> String:
	if _row_view:
		return "  |  ".join(ROW.map(func(who: Array) -> String: return "%s (%.2f m)" % [who[0], who[2]]))
	var title := "%s (%.2f m)" % [CHARACTERS[_index][0], CHARACTERS[_index][2]]
	return title + "  |  %s (%.2f m)" % [_beside()[0], _beside()[2]] if _pair_view else title


func _key_list() -> String:
	var parts: PackedStringArray = []
	for i in _names.size():
		parts.append("%d: %s" % [i + 1, _names[i]])
	return "   ".join(parts)


func _place_camera() -> void:
	var height: float = CHARACTERS[_index][2]
	var middle := Vector3(0.0, height * (0.93 if _face_view else 0.525), 0.0)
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
