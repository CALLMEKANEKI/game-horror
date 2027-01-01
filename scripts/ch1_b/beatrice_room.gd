extends Node3D
## L02 - Beatrice's apartment (Chapter 1 and 2).
## Loads the Blender GLB, converts materials to PS1, and swaps the marker empties for
## the player spawn, lights, doors and Interactable nodes.

const ROOM_SCENE: PackedScene = preload("res://assets/models/beatrice_room.glb")
const DOOR_SCENE: PackedScene = preload("res://scenes/shared/door.tscn")

## Yaw of the player at spawn, degrees. 135 looks toward the bed.
@export var spawn_yaw_deg: float = 135.0

const PROMPTS := {
	"interact_wardrobe": "[E] Chọn trang phục",
	"interact_mirror": "[E] Soi gương",
	"interact_necklace_box": "[E] Mở hộp",
	"interact_window": "[E] Nhìn ra cửa sổ",
	"interact_bed": "[E] Nằm xuống",
	"interact_sofa": "[E] Ngồi xuống",
	"interact_fridge": "[E] Mở tủ lạnh",
	"interact_bookshelf": "[E] Xem kệ sách",
}

## marker name -> Door.setup() settings. Sizes are printed by build_beatrice_room.py ("DOORS:").
const DOORS := {
	"door_front": {"angle": 90.0, "prompt": "[E] Mở cửa", "hinge": -1, "width": 0.895, "height": 2.115},
}

## marker name -> [color, energy, range]
const LIGHTS := {
	"light_ceiling": [Color(1.0, 0.92, 0.8), 1.1, 9.0],
	"light_ceiling_l": [Color(1.0, 0.92, 0.8), 0.9, 7.0],
	"light_ceiling_r": [Color(1.0, 0.92, 0.8), 0.9, 7.0],
	"light_kitchen": [Color(1.0, 0.95, 0.85), 0.8, 4.5],
	"light_lamp_l": [Color(1.0, 0.75, 0.45), 0.7, 3.5],
	"light_lamp_r": [Color(1.0, 0.75, 0.45), 0.7, 3.5],
	"light_window": [Color(0.55, 0.7, 1.0), 0.6, 4.5],
}

var _spawn: Vector3 = Vector3(0.0, 0.05, 0.0)


func _ready() -> void:
	var room := ROOM_SCENE.instantiate()
	add_child(room)
	if not _arg("--no-ps1-mat"):
		Ps1Material.apply_to_tree(room)
	_build_environment()
	_process_markers(room)

	var player := Player.new()
	add_child(player)
	player.global_position = _spawn
	var yaw := spawn_yaw_deg
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			yaw = float(a.substr(6))
	player.rotation.y = deg_to_rad(yaw)

	var hud := Ps1Hud.new()
	hud.enable_post = not _arg("--no-post")
	add_child(hud)
	player.prompt_changed.connect(hud.set_prompt)


func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.33, 0.4)
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


func _process_markers(room: Node) -> void:
	var markers: Array[Node3D] = []
	for node in room.find_children("*", "Node3D", true, false):
		var n := String(node.name)
		if n.begins_with("spawn_") or n.begins_with("light_") or n.begins_with("interact_") or n.begins_with("door_"):
			markers.append(node as Node3D)
	for marker in markers:
		var n := String(marker.name)
		var pos := marker.global_position
		if n == "spawn_player":
			_spawn = Vector3(pos.x, 0.05, pos.z)
		elif LIGHTS.has(n):
			var cfg: Array = LIGHTS[n]
			_add_light(pos, cfg[0], cfg[1], cfg[2])
		elif PROMPTS.has(n):
			_add_interactable(n, pos)
		elif DOORS.has(n):
			_add_door(n, marker)


func _add_light(pos: Vector3, color: Color, energy: float, light_range: float) -> void:
	var light := OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.omni_range = light_range
	light.position = pos
	add_child(light)


func _add_interactable(id: String, pos: Vector3) -> void:
	var item := Interactable.new()
	item.name = id
	item.prompt = PROMPTS[id]
	item.blocks_movement = false
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.45, 0.9, 0.45)
	shape.shape = box
	item.add_child(shape)
	item.position = pos
	item.interacted.connect(_on_interacted.bind(id))
	add_child(item)


func _add_door(id: String, marker: Node3D) -> void:
	var door := DOOR_SCENE.instantiate() as Door
	door.name = id
	door.setup(DOORS[id])
	door.transform = marker.global_transform
	add_child(door)
	for part in marker.get_children():
		part.reparent(door)
	door.interacted.connect(_on_interacted.bind(id))


func _on_interacted(_by: Node, id: String) -> void:
	GameState.set_flag(id)
	print("Interacted: ", id)


## Debug flags after "--" on the command line: --no-post, --no-ps1-mat, --yaw=<degrees>
func _arg(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()
