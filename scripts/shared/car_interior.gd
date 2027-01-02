extends Node3D
## L04 - Car interior on its own: seated camera at the driver's seat (left). The drive of Chapter 1 builds on this script
## (scripts/ch1_b/evening_drive.gd).

const CAR_SCENE: PackedScene = preload("res://assets/models/car_interior.glb")

const PROMPTS := {
	"interact_wheel": "[E] Cầm vô lăng",
	"interact_mirror": "[E] Nhìn gương chiếu hậu",
	"interact_rear_seat": "[E] Nhìn ghế sau",
}

## Interaction boxes that are not the usual 0.4 m cube. The rear seat covers the whole bench.
const BOX_SIZES := {
	"interact_rear_seat": Vector3(1.6, 1.0, 0.6),
}

var _car: Node3D
var _view: SeatedView
var _hud: Ps1Hud
## marker name -> position: cam_driver, cam_passenger, cam_rear
var _seats: Dictionary[String, Vector3] = {}


func _ready() -> void:
	_car = CAR_SCENE.instantiate()
	add_child(_car)
	if not _arg("--no-ps1-mat"):
		Ps1Material.apply_to_tree(_car)
	_build_environment()
	_process_markers(_car)

	_view = SeatedView.new()
	_view.yaw_limit_deg = 160.0  # the rear seat is 157 degrees behind
	add_child(_view)
	_view.position = _seats["cam_driver"]
	var yaw := 0.0
	var pitch := -8.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			yaw = float(a.substr(6))
		elif a.begins_with("--pitch="):
			pitch = float(a.substr(8))
	_view.set_look(0.0, yaw, pitch)

	_hud = Ps1Hud.new()
	_hud.enable_post = not _arg("--no-post")
	add_child(_hud)
	_view.prompt_changed.connect(_hud.set_prompt)


func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.03, 0.04, 0.08)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.28, 0.3, 0.4)
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


func _process_markers(car: Node) -> void:
	var markers: Array[Node3D] = []
	for node in car.find_children("*", "Node3D", true, false):
		var n := String(node.name)
		if n.begins_with("cam_") or n.begins_with("light_") or n.begins_with("interact_"):
			markers.append(node as Node3D)
	for node in car.find_children("*", "VehicleWheel3D", true, false):
		node.name = "interact_wheel"  # the importer reads the suffix "_wheel" as a vehicle wheel and cuts it off
		markers.append(node as Node3D)
	for marker in markers:
		var n := String(marker.name)
		var pos := marker.global_position
		if n.begins_with("cam_"):
			_seats[n] = pos
		elif n == "light_dome":
			var light := OmniLight3D.new()
			light.light_color = Color(1.0, 0.88, 0.65)
			light.light_energy = 0.9
			light.omni_range = 3.2
			light.position = pos
			add_child(light)
		elif PROMPTS.has(n):
			var item := Interactable.new()
			item.name = n
			item.prompt = PROMPTS[n]
			item.blocks_movement = false
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = BOX_SIZES.get(n, Vector3(0.4, 0.4, 0.4))
			shape.shape = box
			item.add_child(shape)
			item.position = pos
			item.interacted.connect(_on_interacted.bind(n))
			add_child(item)


func _on_interacted(_by: Node, id: String) -> void:
	GameState.set_flag(id)
	print("Interacted: ", id)


func _arg(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()
