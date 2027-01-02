extends Node3D
## Trial of the motions for flashback 2 (K decides before the scene is built). Opens alone: F6.
## 1 slap, 2 kick and fall, 3 fall alone, Space again, S slow motion, A and D turn the view.
## For pictures: -- --move=1 --yaw=<degrees>

const TITLES: Array[String] = ["1: Alice tát Beatrice", "2: bố đá Alice, Alice ngã", "3: chỉ ngã"]
const SLOW := 0.3
const DISTANCE := 2.7

var _cast: Array[Actor] = []
var _move: int = 0
var _run: int = 0
var _yaw: float = 0.0
var _camera: Camera3D
var _label: Label


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.16, 0.16, 0.19)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.34, 0.33, 0.36)
	add_child(env)
	for at: Vector3 in [Vector3(1.5, 2.7, 2.0), Vector3(-2.0, 2.4, -1.4)]:
		var light := OmniLight3D.new()
		light.position = at
		light.light_color = Color(1.0, 0.88, 0.70)
		light.light_energy = 1.5
		light.omni_range = 7.0
		add_child(light)
	var ground := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(7.0, 0.1, 7.0)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.34, 0.25, 0.18)
	box.material = wood
	ground.mesh = box
	ground.position.y = -0.05
	add_child(ground)
	_camera = Camera3D.new()
	_camera.fov = 50.0
	add_child(_camera)
	add_child(Ps1Hud.new())
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(8.0, 6.0)
	_label.add_theme_font_size_override("font_size", 13)
	layer.add_child(_label)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--move="):
			_move = clampi(int(a.substr(7)) - 1, 0, 2)
		elif a.begins_with("--yaw="):
			_yaw = deg_to_rad(float(a.substr(6)))
	_play()


func _play() -> void:
	_run += 1
	var run := _run
	for who in _cast:
		who.queue_free()
	_cast.clear()
	var names: Array = [["alice_diner", "beatrice_young"], ["father_past", "alice_diner"], ["alice_diner"]][_move]
	var gap: float = [Blows.SLAP_DISTANCE, Blows.KICK_DISTANCE, 0.0][_move]
	for i in names.size():
		var who := Actor.create(names[i])
		add_child(who)
		var apron := who.find_child("Apron", true, false) as Node3D
		if apron != null:
			apron.visible = false
		who.position.x = gap * (i - 0.5)
		who.rotation.y = PI / 2.0 if i == 0 else -PI / 2.0
		who.play("idle")
		_cast.append(who)
	await get_tree().create_timer(0.6).timeout
	if run != _run:
		return
	match _move:
		0: await Blows.slap(_cast[0], _cast[1])
		1: await Blows.kick(_cast[0], _cast[1])
		2: await Blows.fall(_cast[0])


func _process(delta: float) -> void:
	_yaw += (float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))) * delta * 1.8 / Engine.time_scale
	_camera.position = Vector3(sin(_yaw) * DISTANCE, 1.25, cos(_yaw) * DISTANCE)
	_camera.look_at(Vector3(0.0, 0.85, 0.0))
	_label.text = "%s%s\n1 2 3: chọn   Cách: xem lại   S: quay chậm   A D: xoay" % [TITLES[_move], "  (chậm)" if Engine.time_scale < 1.0 else ""]


func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	match key.physical_keycode:
		KEY_1, KEY_2, KEY_3:
			_move = key.physical_keycode - KEY_1
			_play()
		KEY_SPACE:
			_play()
		KEY_S:
			Engine.time_scale = 1.0 if Engine.time_scale < 1.0 else SLOW


func _exit_tree() -> void:
	Engine.time_scale = 1.0
