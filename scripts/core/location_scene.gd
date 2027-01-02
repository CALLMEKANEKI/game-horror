extends Node3D
## Generic walkable location driven by data/locations/<id>.json (written by blender/scripts/props.py).
## The GLB provides geometry plus marker empties: spawn_player, light_*, interact_*, door_* (on the hinge).

@export_file("*.json") var config_path: String = ""
## Which marker spawn_<id> the player starts on. Command line for a look at one of them: -- --spawn=<id>
@export var spawn_id: String = "player"

## Ambient is scaled down so lamps and windows read as light sources (more contrast).
const AMBIENT_SCALE := 0.7

const DOOR_SCENE: PackedScene = preload("res://scenes/shared/door.tscn")

var _cfg: Dictionary = {}
var _player: Player
var _hud: Ps1Hud
var _bathroom: Bathroom


func _ready() -> void:
	_cfg = _load_config()
	if _cfg.is_empty():
		push_error("LocationScene: bad config %s" % config_path)
		return
	var model: Node = (load(_cfg["glb"]) as PackedScene).instantiate()
	add_child(model)
	if not _arg("--no-ps1-mat"):
		Ps1Material.apply_to_tree(model)
	if _cfg.has("storey"):
		_split_storeys(model, float(_cfg["storey"]))
	_build_environment()

	for a in OS.get_cmdline_user_args():
		if a.begins_with("--spawn="):
			spawn_id = a.substr(8)
	var spawn := Vector3(0.0, 0.05, 0.0)
	var markers: Array[Node3D] = []
	for node in model.find_children("*", "Node3D", true, false):
		var n := String(node.name)
		if n == "spawn_" + spawn_id or n.begins_with("light_") or n.begins_with("interact_") or n.begins_with("door_"):
			markers.append(node as Node3D)
	for marker in markers:
		var n := String(marker.name)
		var pos := marker.global_position
		if n == "spawn_" + spawn_id:
			spawn = Vector3(pos.x, pos.y + 0.05, pos.z)
		elif n.begins_with("light_"):
			_add_light(n, pos)
		elif n.begins_with("door_"):
			_add_door(n, marker)
		elif _cfg["prompts"].has(n):
			_add_interactable(n, pos)

	_player = Player.new()
	add_child(_player)
	_player.global_position = spawn
	var yaw := float(_cfg.get("spawns", {}).get(spawn_id, _cfg.get("spawn_yaw", 0.0)))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			yaw = float(a.substr(6))
	_player.rotation.y = deg_to_rad(yaw)

	_hud = Ps1Hud.new()
	_hud.enable_post = not _arg("--no-post")
	add_child(_hud)
	_player.prompt_changed.connect(_hud.set_prompt)

	if _cfg["prompts"].has("interact_bath_sink"):
		_bathroom = Bathroom.new(_player, _hud, config_path.get_file().get_basename())
		add_child(_bathroom)

	if _cfg.get("rain", false):
		_add_rain(_player)


## Each floor is lit by its own lamps only. What reaches through both (walls of the stairs) gets both.
func _split_storeys(model: Node, height: float) -> void:
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var box := mesh.global_transform * mesh.get_aabb()
		if box.position.y > height - 0.1:
			mesh.layers = Ps1Material.UPPER_LAYER
		elif box.end.y > height + 0.5:
			mesh.layers |= Ps1Material.UPPER_LAYER


func _load_config() -> Dictionary:
	var text := FileAccess.get_file_as_string(config_path)
	var data: Variant = JSON.parse_string(text)
	return data if typeof(data) == TYPE_DICTIONARY else {}


func _color(a: Array) -> Color:
	return Color(a[0], a[1], a[2])


func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = _color(_cfg["bg"])
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = _color(_cfg["ambient"]) * Color(AMBIENT_SCALE, AMBIENT_SCALE, AMBIENT_SCALE, 1.0)
	var fog: Variant = _cfg.get("fog")
	if typeof(fog) == TYPE_DICTIONARY:
		env.fog_enabled = true
		env.fog_light_color = _color(fog["color"])
		env.fog_density = float(fog["density"])
		if fog.has("end"):  # night city: haze by distance, thicker towards the street
			env.fog_mode = Environment.FOG_MODE_DEPTH
			env.fog_depth_begin = float(fog["begin"])
			env.fog_depth_end = float(fog["end"])
			env.fog_depth_curve = float(fog["curve"])
			env.fog_height = float(fog["height"])
			env.fog_height_density = float(fog["height_density"])
			env.fog_sky_affect = 0.0
	var sky: Variant = _cfg.get("sky")
	if typeof(sky) == TYPE_DICTIONARY:
		_add_sky(env, sky)
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


## Night sky with the glow of the city at the horizon. Only seen, it does not light the scene.
func _add_sky(env: Environment, cfg: Dictionary) -> void:
	var mat := ProceduralSkyMaterial.new()
	mat.sky_top_color = _color(cfg["top"])
	mat.sky_horizon_color = _color(cfg["horizon"])
	mat.sky_curve = float(cfg["curve"])
	mat.ground_bottom_color = _color(cfg["ground"])
	mat.ground_horizon_color = _color(cfg["ground"])
	env.sky = Sky.new()
	env.sky.sky_material = mat
	env.background_mode = Environment.BG_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED


func _add_light(id: String, pos: Vector3) -> void:
	var cfg: Dictionary = _cfg["lights"].get(id, {})
	var light := OmniLight3D.new()
	light.light_color = _color(cfg.get("color", [1.0, 0.9, 0.75]))
	light.light_energy = float(cfg.get("energy", 1.0))
	light.omni_range = float(cfg.get("range", 6.0))
	light.position = pos
	light.name = id
	if _cfg.has("storey") and not cfg.get("both_storeys", false):
		light.light_cull_mask &= ~(1 | Ps1Material.CEILING_LAYER) if pos.y > float(_cfg["storey"]) else ~Ps1Material.UPPER_LAYER
	if cfg.get("side_room", false):
		light.light_cull_mask &= ~Ps1Material.CEILING_LAYER
	add_child(light)


## Lamp of a room in a house with named lamps (_lamp() in locs_ch1.py). share: 0 = off, 1 = as built.
func set_lamp(room: String, share: float) -> void:
	var light := get_node_or_null("light_" + room) as OmniLight3D
	if light != null:
		light.light_energy = float(_cfg["lights"]["light_" + room]["energy"]) * share
	for mesh: MeshInstance3D in find_children("Lamp_%s*" % room, "MeshInstance3D", true, false):
		for i in mesh.get_surface_override_material_count():
			var material := mesh.get_surface_override_material(i) as ShaderMaterial
			if material != null and share < 0.5:
				material.set_shader_parameter("emission_strength", 0.0)
				material.set_shader_parameter("tint", Color(0.35, 0.35, 0.38))


func _add_interactable(id: String, pos: Vector3) -> void:
	var item := Interactable.new()
	item.name = id
	item.prompt = _cfg["prompts"][id]
	item.blocks_movement = false
	item.needs_sight = id.begins_with("interact_bath_")
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	# thin enough not to stick out of the back of a 12 cm wall
	box.size = Vector3(0.36, 1.0, 0.36) if item.needs_sight else Vector3(0.6, 1.0, 0.6)
	shape.shape = box
	item.add_child(shape)
	item.position = pos
	item.interacted.connect(_on_interacted.bind(id))
	add_child(item)


func _add_door(id: String, marker: Node3D) -> void:
	var cfg: Variant = (_cfg.get("doors", {}) as Dictionary).get(id)
	if typeof(cfg) != TYPE_DICTIONARY:
		push_error("LocationScene: no config for %s" % id)
		return
	var door := DOOR_SCENE.instantiate() as Door
	door.name = id
	door.setup(cfg)
	door.transform = marker.global_transform
	add_child(door)
	for part in marker.get_children():
		part.reparent(door)
	door.interacted.connect(_on_interacted.bind(id))


func _on_interacted(_by: Node, id: String) -> void:
	GameState.set_flag(id)
	print("Interacted: ", id)
	if id.begins_with("interact_bath_"):
		_bathroom.use(id, (get_node(id) as Node3D).global_position)


func _add_rain(player: Node3D) -> void:
	var rain := CPUParticles3D.new()
	rain.amount = 700
	rain.lifetime = 0.8
	rain.local_coords = false
	rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	rain.emission_box_extents = Vector3(9.0, 0.1, 9.0)
	rain.direction = Vector3(0.0, -1.0, 0.0)
	rain.spread = 2.0
	rain.gravity = Vector3(0.0, -22.0, 0.0)
	rain.initial_velocity_min = 8.0
	rain.initial_velocity_max = 10.0
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.012, 0.5, 0.012)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.65, 0.75, 0.95)
	mesh.material = mat
	rain.mesh = mesh
	rain.position = Vector3(0.0, 7.0, 0.0)
	player.add_child(rain)


func _arg(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()
