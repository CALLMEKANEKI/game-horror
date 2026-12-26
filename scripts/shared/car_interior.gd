extends Node3D
## L04 - Car interior. Seated camera at the driver's seat (Beatrice drives in Chapter 1).

const CAR_SCENE: PackedScene = preload("res://assets/models/car_interior.glb")

const PROMPTS := {
	"interact_wheel": "[E] Cầm vô lăng",
	"interact_mirror": "[E] Nhìn gương chiếu hậu",
	"interact_rear_seat": "[E] Nhìn ghế sau",
}

var _cam_pos: Vector3 = Vector3(0.45, 1.12, 0.0)


func _ready() -> void:
	var car := CAR_SCENE.instantiate()
	add_child(car)
	if not _arg("--no-ps1-mat"):
		Ps1Material.apply_to_tree(car)
	_build_environment()
	_process_markers(car)

	var view := SeatedView.new()
	add_child(view)
	view.position = _cam_pos
	var yaw := 0.0
	var pitch := -8.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			yaw = float(a.substr(6))
		elif a.begins_with("--pitch="):
			pitch = float(a.substr(8))
	view.set_look(0.0, yaw, pitch)

	var hud := Ps1Hud.new()
	hud.enable_post = not _arg("--no-post")
	add_child(hud)
	view.prompt_changed.connect(hud.set_prompt)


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
	for marker in markers:
		var n := String(marker.name)
		var pos := marker.global_position
		if n == "cam_driver":
			_cam_pos = pos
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
			box.size = Vector3(0.4, 0.4, 0.4)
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
