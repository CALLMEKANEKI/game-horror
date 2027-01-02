extends SceneTree
## Headless test for the order of the scenes in Chapter 1, day 1 (scripts/core/story_flow.gd).
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_story_flow.gd
##
## Exit code 0 = every check passed.

const MENU := "res://scenes/location_menu.tscn"
const ROOM := "res://scenes/ch1_b/beatrice_room.tscn"
const CAR := "res://scenes/shared/car_interior.tscn"
const OFFICE := "res://scenes/ch1_b/office_day.tscn"
const DRIVE := "res://scenes/ch1_b/evening_drive.tscn"

var _flow: Node
var _state: Node
var _seen: Array[String] = []
var _failed := 0
var _checks := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	_flow = root.get_node("StoryFlow")
	_state = root.get_node("GameState")
	scene_changed.connect(func() -> void: _seen.append(current_scene.scene_file_path))

	_check(ProjectSettings.get_setting("application/run/main_scene") == MENU, "canh chinh la menu")
	for step: Dictionary in _flow.STEPS:
		_check(ResourceLoader.exists(step["scene"]), "%s: co file canh" % step["id"])
	await _open(MENU)
	_check(not _flow.is_active(), "menu: chua vao truyen")

	_state.set_flag("old_flag")
	_state.record_choice("old_choice", "x")
	await _play()
	_check(_state.flags.is_empty() and _state.choices.is_empty(), "choi moi: co va lua chon cu da xoa")

	_press("interact_bed")
	await _frames(90)
	_check(_at(ROOM, "l02_morning"), "L02: bam do vat khac thi o lai")
	await _test_outfit()
	_press("door_front")
	_press("interact_bed")
	await _frames(20)
	_check(current_scene.scene_file_path == ROOM and not paused, "L02: thay cua mo truoc khi toi man hinh")
	await _frames(25)
	_check(paused, "L02: man hinh toi dan thi dung hinh")
	await _settle()
	_check(_at(OFFICE, "l01_office"), "L02 -> L01 (di lam)")
	await _test_office()
	_check(_at(DRIVE, "l04_drive"), "L01 -> L04 (len xe)")
	await _test_drive()
	await _until(func() -> bool: return current_scene.speed > 3.0)
	await _until(func() -> bool: return _flow._black.modulate.a > 0.99)
	await _frames(5)
	_check((_flow._label as Label).text == "Hết ngày 1" and _flow._black.modulate.a > 0.99, "het truyen: hien '%s'" % _flow._label.text)
	await _frames(180)
	_check(current_scene.scene_file_path == MENU and not _flow.is_active() and not paused and _flow._black.modulate.a == 0.0, "het truyen: ve menu, man hinh sang lai")
	_check(_seen.slice(-4) == ([ROOM, OFFICE, DRIVE, MENU] as Array[String]), "khong qua menu giua chung")

	await _open(CAR)
	var wheel := current_scene.get_node("interact_wheel") as Node3D
	_check(wheel.global_position.distance_to(Vector3(-0.45, 0.95, -0.62)) < 0.01, "L04: diem bam E nam o vo lang, ben trai")
	await _test_seat("interact_rear_seat", "[E] Nhìn ghế sau")
	await _test_seat("interact_mirror", "[E] Nhìn gương chiếu hậu")

	await _open(MENU)
	await _play()
	_check(_at(ROOM, "l02_morning") and _state.flags.is_empty(), "choi lai lan hai: sach trang thai")
	await _test_f1()

	await _open(DRIVE)
	await _frames(200)
	current_scene._pick_up_alice()
	await _frames(90)
	await _key(KEY_F1)
	await _frames(400)
	_check(current_scene.scene_file_path == MENU, "F1 giua luc Alice len xe: ve menu, khong loi")
	for scene: Array in [[ROOM, "door_front"], [CAR, "interact_wheel"]]:
		await _open(scene[0])
		_press(scene[1])
		await _frames(120)
		_check(current_scene.scene_file_path == scene[0] and not paused, "mo canh le %s: '%s' khong chuyen canh" % [(scene[0] as String).get_file(), scene[1]])

	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


## F1 right after the door is opened: the waiting transition must be dropped.
func _test_f1() -> void:
	_press("interact_wardrobe")
	await _key(KEY_1)
	_press("door_front")
	await _frames(5)
	await _key(KEY_F1)
	await _frames(240)
	_check(current_scene.scene_file_path == MENU and not _flow.is_active() and not paused, "F1 luc cua dang mo: ve menu va o lai menu")


## Dressing in L02, with real keys: E, Esc, arrows, Enter, numbers.
func _test_outfit() -> void:
	var player := root.get_camera_3d().get_parent() as Player
	var door := current_scene.get_node("door_front") as Door
	var panel: ChoicePanel = current_scene._panel
	_press("door_front")
	await _frames(5)
	_check(door.get_prompt() == "Đã khóa", "L02: bam E o cua khi chua thay do thay '%s'" % door.get_prompt())
	await _frames(120)
	_check(_at(ROOM, "l02_morning") and not door.is_open and door.get_prompt() == "Chưa thay đồ", "L02: chua thay do thi cua khoa")

	var wardrobe := current_scene.get_node("interact_wardrobe") as Node3D
	var reached := false
	for offset: Vector3 in [Vector3(1, 0, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 0, -1)]:
		if not reached:
			player.global_position = Vector3(wardrobe.global_position.x, 0.05, wardrobe.global_position.z) + offset
			player.rotation.y = atan2(offset.x, offset.z)
			root.get_camera_3d().rotation.x = -0.35
			await _frames(20)
			reached = player._last_prompt == "[E] Chọn trang phục"
	_check(reached, "L02: dung truoc tu thay '%s'" % player._last_prompt)

	await _key(KEY_E)
	_check(panel.is_open() and not player.controls_enabled, "L02: bam E o tu thi hien bang, nhan vat dung yen")
	await _key(KEY_ESCAPE)
	_check(not panel.is_open() and player.controls_enabled and door.locked and _state.choices.is_empty(), "L02: Esc dong bang, chua chon, cua van khoa")
	await _key(KEY_E)
	await _key(KEY_DOWN)
	await _key(KEY_ENTER)
	_check(_state.choices.get("ch1_day1_outfit") == "slip_dress" and not panel.is_open(), "L02: mui ten + Enter chon bo thu hai")
	await _key(KEY_E)
	await _key(KEY_3)
	_check(_state.choices.get("ch1_day1_outfit") == "red_top", "L02: mo lai doi sang bo thu ba")
	_check(not door.locked and door.get_prompt() == "[E] Mở cửa" and player.controls_enabled, "L02: chon xong thi cua mo duoc")
	for option: Dictionary in current_scene._outfits["options"]:
		_check(option.get("kaine_line", "") != "", "trang phuc '%s' co cau cua Kaine" % option["id"])


## Presses and releases a real key.
func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var key := InputEventKey.new()
		key.keycode = code
		key.physical_keycode = code
		key.pressed = down
		Input.parse_input_event(key)
		await _frames(3)


## Walks to her desk with real keys, answers wrong once, leaves the desk once, then finishes the eight lines.
func _test_office() -> void:
	var player := root.get_camera_3d().get_parent() as Player
	var task: OfficeTask = current_scene._task
	_check(current_scene._box.is_playing(), "L01: vao canh thi co doc thoai")
	await _hear(current_scene._box)
	var from := player.global_position
	Input.action_press("move_forward")
	await _frames(40)
	Input.action_release("move_forward")
	_check(player.global_position.distance_to(from) > 1.0, "L01: di lai duoc")
	var desk := (current_scene.get_node("interact_computer") as Node3D).global_position
	var found := 0
	for step in 16:
		var side := Vector3(0, 0, 1).rotated(Vector3.UP, step * TAU / 16)
		player.global_position = Vector3(desk.x, 0.05, desk.z) + side * 0.95
		player.velocity = Vector3.ZERO
		player.rotation.y = atan2(side.x, side.z)
		root.get_camera_3d().rotation.x = -0.5
		await _frames(12)
		if player.current_prompt() == "[E] Làm việc trên máy tính" and player.global_position.y > -0.1:
			found += 1
			if found == 1:
				_check(current_scene._hud._prompt_label.text == player.current_prompt(), "L01: loi nhac hien tren man hinh")
				await _key(KEY_E)
				_check(task.is_open() and not player.controls_enabled, "L01: bam E thi mo bang nhap lieu, nhan vat dung yen")
				await _key(KEY_2)
				_check(task.line == 0 and task._note.text.begins_with("Sai"), "L01: tra loi sai thi lam lai dong do")
				await _key(KEY_1)
				_check(task.line == 1, "L01: tra loi dung thi sang dong sau")
				await _key(KEY_ESCAPE)
				_check(not task.is_open() and player.controls_enabled and task.line == 1, "L01: Esc roi ban, giu dong dang lam")
	_check(found >= 3, "L01: may tinh bam duoc tu %d/16 phia" % found)
	_press("interact_computer")
	_check(task.is_open(), "L01: ngoi lai lam tiep")
	while task.is_open():
		var before: int = task.line
		await _key(KEY_1 if task._data["lines"][task.line]["same"] else KEY_2)
		if task.is_open() and task.line == before:
			_check(false, "L01: dong %d khong nhan dap an dung" % (before + 1))
			break
		await _frames(110)
	_check(task.is_done() and player.controls_enabled, "L01: xong 8 dong")
	_press("interact_computer")
	_check(not task.is_open(), "L01: lam xong thi khong mo lai")
	await _hear(current_scene._box)
	await _settle()


## The whole drive: every line with E, the look back in the nightmare, Alice, the answer to Kaine.
func _test_drive() -> void:
	var s := current_scene
	var view: SeatedView = s._view
	var box: Node = s._box
	_check(view.position.x > 0.3 and s._kaine.visible and s._kaine.position.x < -0.3, "L04: Kaine ngoi lai ben trai, Beatrice ben phai")
	_check(s.speed > 8.0 and s._world == s._loop, "L04: xe dang chay")
	var far := 0.0
	var before: float = s._travelled
	for i in 500:                           # longer than one piece of street
		await process_frame
		far = maxf(far, absf(s._loop.position.z))
	_check(s._travelled - before > 56.0 and far < 56.01, "L04: pho lap lai lien tuc, da chay %.0f m" % (s._travelled - before))
	await _hear(box)
	await _until(func() -> bool: return view.position.x < -0.3 and box.is_playing())
	_check(not s._kaine.visible and not s._lovers.visible, "ac mong: Beatrice cam lai, khong co Kaine")
	await _hear(box)
	await _until(func() -> bool: return s._lovers.visible and box.is_playing())
	await _hear(box)
	await _frames(120)
	_check(view.controls_enabled and not s._truck.visible, "ac mong: doi nguoi choi tu nhin ra sau")
	view.set_look(0.0, -150.0, -8.0)        # what the mouse does
	await _until(func() -> bool: return box.is_playing())
	_check(not view.controls_enabled and absf(view.yaw_deg() + 142.0) < 1.0, "ac mong: quay ra sau thi vao doan cat canh")
	await _hear(box)
	await _until(func() -> bool: return s._truck.visible)
	await _until(func() -> bool: return not s._truck.visible)
	_check(absf(view.yaw_deg()) < 1.0 and s._cover.modulate.a == 1.0, "ac mong: quay len, xe tai lao toi, man hinh toi")
	await _until(func() -> bool: return box.is_playing())
	_check(s._kaine.visible and not s._lovers.visible and view.position.x > 0.3 and view.controls_enabled and s._world == s._roadside, "tinh day: Kaine van lai, Beatrice o ghe phu")
	_check(s._outfit_line().begins_with("Đứng từ đầu đường"), "Kaine noi dung cau theo bo da chon")
	await _hear(box)
	await _until(func() -> bool: return s.speed == 0.0)
	var alice: Actor = s._alice
	_check(alice.global_position.distance_to(Vector3(4.9 - 2.45, 0.15 - 0.28, 1.35)) < 0.05, "xe dung canh Alice")
	var door := s._car.find_child("door_rear_r", true, false) as Node3D
	await _until(func() -> bool: return door.rotation.y > 1.2)
	_check(alice.global_position.x > 1.2, "cua sau mo khi Alice con o ngoai")
	await _until(func() -> bool: return box.is_playing())
	var hips := alice.to_global(alice._bone_at("hips"))
	_check(door.rotation.y < 0.01 and absf(hips.x) < 0.4 and hips.z > 0.9 and hips.z < 1.3 and view.controls_enabled, "Alice ngoi ghe sau, cua da dong")
	await _hear(box)
	_check(_state.choices.get("ch1_day1_anger") == "stay_silent" and _state.choices.get("ch1_day1_outfit") == "red_top", "lua chon tren xe va trang phuc deu duoc luu")


## Presses E until the conversation is over. A question is answered with the second option.
func _hear(box: Node) -> void:
	for i in 200:
		if not box.is_playing():
			return
		await _key(KEY_2 if box._panel.is_open() else KEY_E)
	_check(false, "hoi thoai khong ket thuc")


func _until(condition: Callable) -> void:
	for i in 1800:
		if condition.call():
			return
		await process_frame
	_check(false, "doi qua lau")


## Turns the head as far as the view allows and counts the directions that show the prompt.
func _test_seat(id: String, prompt: String) -> void:
	var view := root.get_camera_3d().get_parent() as SeatedView
	var found := 0
	for yaw in range(-int(view.yaw_limit_deg), int(view.yaw_limit_deg) + 1, 5):
		for pitch in range(-45, 11, 5):
			view.set_look(0.0, yaw, pitch)
			await physics_frame
			await physics_frame
			if view._last_prompt == prompt:
				found += 1
	view.set_look(0.0)
	_check(found >= 3, "L04: '%s' thay duoc tu %d huong nhin" % [id, found])


## Presses the real button in the menu.
func _play() -> void:
	(current_scene.find_child("Play", true, false) as Button).pressed.emit()
	await _settle()


## The same call the player makes when E is pressed.
func _press(id: String) -> void:
	current_scene.get_node(id).interact(root.get_camera_3d().get_parent())


func _open(path: String) -> void:
	change_scene_to_file(path)
	await scene_changed
	await _frames(3)


## Long enough for the door, both fades and the scene change.
func _settle() -> void:
	await _frames(150)


func _at(path: String, id: String) -> bool:
	return current_scene.scene_file_path == path and _flow.step_id() == id and not paused and _flow._black.modulate.a == 0.0


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])
