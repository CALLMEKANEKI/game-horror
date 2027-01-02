extends SceneTree
## Headless test for day 1 of Chapter 1, played with real keys. Days 2 and 3: tools/test_chapter1.gd (scripts/core/story_flow.gd).
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_story_flow.gd
##
## Exit code 0 = every check passed.

const MENU := "res://scenes/location_menu.tscn"
const ROOM := "res://scenes/ch1_b/beatrice_room.tscn"
const CAR := "res://scenes/shared/car_interior.tscn"
const OFFICE := "res://scenes/ch1_b/office_day.tscn"
const DRIVE := "res://scenes/ch1_b/evening_drive.tscn"
const DINNER := "res://scenes/ch1_b/family_dinner.tscn"
const FLASHBACK_1 := "res://scenes/ch1_b/flashback_1.tscn"
const HOME := "res://scenes/ch1_b/drive_home.tscn"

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
	_state.save_path = "user://save_test_day1.json"      # never the save of the player
	scene_changed.connect(func() -> void: _seen.append(current_scene.scene_file_path))

	_check(ProjectSettings.get_setting("application/run/main_scene") == MENU, "canh chinh la menu")
	for step: Dictionary in _flow.STEPS:
		_check(step.has("card") or ResourceLoader.exists(step["scene"]), "%s: co file canh" % step["id"])
	await _open(MENU)
	_check(not _flow.is_active(), "menu: chua vao truyen")

	_state.set_flag("old_flag")
	_state.record_choice("old_choice", "x")
	await _play()
	_check(_state.flags.is_empty() and _state.choices.is_empty(), "choi moi: co va lua chon cu da xoa")

	_check(current_scene._box.is_playing() and current_scene._hud._goals != null, "L02: vao canh co cau mo dau va bang chi dan")
	await _hear(current_scene._box)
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
	await _until(func() -> bool: return current_scene != null and current_scene.scene_file_path == DINNER)
	await _settle()
	_check(_at(DINNER, "l05_dinner"), "L04 -> L05 (an toi)")
	await _test_dinner()
	await _until(func() -> bool: return current_scene != null and current_scene.scene_file_path == HOME)
	await _settle()
	_check(_at(HOME, "l04_home"), "L05 -> L04 (dua ve)")
	await _test_home()
	await _until(func() -> bool: return current_scene != null and current_scene.scene_file_path == FLASHBACK_1)
	await _settle()
	_check(_at(FLASHBACK_1, "flashback_1"), "L04 -> flashback 1")
	_state.set_flag("flashback_1_done")      # played through in test_chapter1
	await _until(func() -> bool: return _flow.step_id() == "day2_morning")
	await _settle()
	_check(_at(ROOM, "day2_morning") and _state.current_day == 2, "het ngay 1: qua flashback 1 roi sang ngay 2, khong ve menu")
	_check(_seen.slice(-7) == ([ROOM, OFFICE, DRIVE, DINNER, HOME, FLASHBACK_1, ROOM] as Array[String]), "khong qua menu giua chung")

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
	await _hear(current_scene._box)
	_press("interact_wardrobe")
	await _hear(current_scene._box)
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

	_press("interact_mirror")
	_check(not current_scene._mirror.is_open() and player.controls_enabled, "L02: chua thay do thi chua soi guong duoc")
	await _key(KEY_E)
	_check(current_scene._box.is_playing() and not panel.is_open(), "L02: mo tu thi Beatrice noi truoc")
	await _hear(current_scene._box)
	_check(panel.is_open() and not player.controls_enabled, "L02: bam E o tu thi hien bang, nhan vat dung yen")
	await _key(KEY_ESCAPE)
	_check(not panel.is_open() and player.controls_enabled and door.locked and _state.choices.is_empty(), "L02: Esc dong bang, chua chon, cua van khoa")
	await _key(KEY_E)
	await _hear(current_scene._box)
	await _key(KEY_DOWN)
	await _key(KEY_ENTER)
	_check(_state.choices.get("ch1_day1_outfit") == "slip_dress" and not panel.is_open(), "L02: mui ten + Enter chon bo thu hai")
	await _test_mirror(player)
	await _key(KEY_E)
	await _hear(current_scene._box)
	await _key(KEY_3)
	_check(_state.choices.get("ch1_day1_outfit") == "red_top", "L02: mo lai doi sang bo thu ba")
	_check(not door.locked and door.get_prompt() == "[E] Mở cửa" and player.controls_enabled, "L02: chon xong thi cua mo duoc")
	for option: Dictionary in current_scene._outfits["options"]:
		_check(option.get("kaine_line", "") != "", "trang phuc '%s' co cau cua Kaine" % option["id"])


## The mirror with real input: turn, face, zoom, leave. Every outfit has its model.
func _test_mirror(player: Player) -> void:
	var mirror: Node = current_scene._mirror
	for option: Dictionary in current_scene._outfits["options"]:
		_check(mirror.has_model(option["id"]), "guong: co model bo '%s'" % option["id"])
	_press("interact_mirror")
	await _frames(3)
	_check(mirror.is_open() and root.get_camera_3d() == mirror._camera and not player.controls_enabled, "guong: chuyen sang goc nhin thu ba")
	_check(String(mirror._who.name) == "beatrice_slip_dress", "guong: dung bo dang mac")
	var yaw: float = mirror._yaw
	Input.action_press("move_right")
	await _frames(20)
	Input.action_release("move_right")
	_check(mirror._yaw > yaw + 0.3, "guong: D xoay quanh")
	var motion := InputEventMouseMotion.new()
	motion.relative = Vector2(100, 0)
	yaw = mirror._yaw
	Input.parse_input_event(motion)
	await _frames(3)
	_check(mirror._yaw < yaw - 0.3, "guong: chuot xoay quanh")
	await _key(KEY_F)
	var near: float = mirror._distance
	_check(mirror._face and near < 0.8, "guong: F can mat")
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	Input.parse_input_event(wheel)
	await _frames(3)
	_check(mirror._distance < near, "guong: lan chuot phong to")
	await _key(KEY_E)
	await _frames(3)
	_check(not mirror.is_open() and root.get_camera_3d() == player._camera and player.controls_enabled, "guong: E tra lai goc nhin thu nhat")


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
	var kaine: Node3D = current_scene._kaine
	_check(kaine.visible and kaine.global_position.distance_to((current_scene.get_node("interact_desk_kaine") as Node3D).global_position) < 1.5, "L01: Kaine ngoi o ban cua minh")
	await _hear(current_scene._box)
	var from := player.global_position
	Input.action_press("move_forward")
	await _frames(40)
	Input.action_release("move_forward")
	_check(player.global_position.distance_to(from) > 1.0, "L01: di lai duoc")
	var desk := (current_scene.get_node("interact_computer") as Node3D).global_position
	player.global_position = Vector3(desk.x, 0.05, desk.z + 0.95)
	player.velocity = Vector3.ZERO
	await _until(func() -> bool: return current_scene._box.is_playing())
	var eyes := player.eye_position()
	_check(player.seated and eyes.y > 1.1 and eyes.y < 1.3 and absf(eyes.x - desk.x) < 0.05, "L01: toi ban thi Beatrice ngoi xuong (mat cao %.2f m) roi dong nghiep noi" % eyes.y)
	_check(not player.controls_enabled, "L01: dang noi thi camera khoa")
	await _frames(40)
	_check(_looks_at(current_scene._talk.point_of(current_scene._talk.people["Đồng nghiệp"])) < 6.0, "L01: camera quay sang dong nghiep")
	await _hear_until(current_scene._box, "làm sai sao")
	await _frames(70)
	_check(_looks_at(kaine.head_position()) < 3.0 and root.get_camera_3d().fov < 30.0, "L01: camera phong to ve phia Kaine")
	await _hear(current_scene._box)
	await _frames(60)
	_check(player.controls_enabled and root.get_camera_3d().fov > 74.0, "L01: noi xong thi nhin tu do, het phong to")
	from = player.global_position
	Input.action_press("move_forward")
	await _frames(30)
	Input.action_release("move_forward")
	_check(player.global_position.distance_to(from) < 0.01, "L01: dang ngoi thi khong di duoc")
	_check(player.current_prompt() == "[E] Làm việc trên máy tính", "L01: ngoi tai ban thay loi nhac '%s'" % player.current_prompt())
	_check(current_scene._hud._prompt_label.text == player.current_prompt(), "L01: loi nhac hien tren man hinh")
	await _key(KEY_E)
	_check(task.is_open() and not player.controls_enabled, "L01: bam E thi mo bang nhap lieu")
	await _key(KEY_2)
	_check(task.line == 0 and task._note.text.begins_with("Sai"), "L01: tra loi sai thi lam lai dong do")
	await _key(KEY_1)
	_check(task.line == 1, "L01: tra loi dung thi sang dong sau")
	await _key(KEY_ESCAPE)
	_check(not task.is_open() and player.controls_enabled and task.line == 1, "L01: Esc roi bang, giu dong dang lam")
	_press("interact_computer")
	_check(task.is_open(), "L01: ngoi lai lam tiep")
	await _do_task(task)
	_check(task.is_done(), "L01: xong 8 dong")
	var screen: Node = current_scene._messages
	await _until(func() -> bool: return screen.is_open())
	_check(screen.is_open() and not player.controls_enabled, "L01: xong viec thi hien tin nhan")
	for i in 20:
		if screen.is_open():
			await _key(KEY_E)
	_check(not screen.is_open(), "L01: doc het tin nhan")
	var others: Array = current_scene._seated.slice(0, 5)
	var chairs := others.map(func(who: Actor) -> Vector3: return who.position)
	await _until(func() -> bool: return kaine.position.z < -9.2)
	_check(others.map(func(who: Actor) -> Vector3: return who.position) == chairs, "L01: Kaine vao phong hop thi nam nguoi kia van ngoi")
	_check(_looks_at(current_scene.DOOR_LOOK) < 1.0, "L01: camera nhin co dinh vao cua")
	await _until(func() -> bool: return current_scene._box.is_playing())
	_check("Lại họp" in current_scene._box._text_label.text, "L01: Beatrice nghi '%s'" % current_scene._box._text_label.text)
	await _frames(200)
	_check(_looks_at(current_scene.DOOR_LOOK) < 1.0, "L01: nam nguoi kia di thi camera van o cua")
	await _hear(current_scene._box)
	await _until(func() -> bool: return player.controls_enabled)
	_check(current_scene._cover.modulate.a == 0.0 and task.line == 0 and task._data["lines"].size() in range(4, 7), "L01: hop roi thi con %d dong nua" % task._data["lines"].size())
	await _frames(5)
	_check(player.current_prompt() == "[E] Làm việc trên máy tính", "L01: lai co loi nhac lam viec")
	await _key(KEY_E)
	_check(task.is_open(), "L01: bam E thi lam tiep luot hai")
	await _do_task(task)
	_check(task.is_done(), "L01: xong luot hai")
	await _until(func() -> bool: return current_scene._cover.modulate.a > 0.5)
	for who: Actor in current_scene._seated.slice(0, 5) + [kaine]:
		_check(who.position.z < -9.2 and who.position.x > 8.0, "L01: %s da vao phong hop" % who.name)
	await _until(func() -> bool: return current_scene._box.is_playing())
	_check(not kaine.visible and current_scene._clock.text == "18:00", "L01: man hinh den '18:00', Kaine da xuong xe")
	_press("interact_computer")
	_check(not task.is_open(), "L01: lam xong thi khong mo lai")
	await _hear(current_scene._box)
	await _settle()


## Every line that is left, with the right answer.
func _do_task(task: OfficeTask) -> void:
	while task.is_open():
		var before: int = task.line
		await _key(KEY_1 if task._data["lines"][task.line]["same"] else KEY_2)
		if task.is_open() and task.line == before:
			_check(false, "L01: dong %d khong nhan dap an dung" % (before + 1))
			break
		await _frames(110)


## The whole drive: every line with E, the look back in the nightmare, Alice, the answer to Kaine.
func _test_drive() -> void:
	var s := current_scene
	for i in 2:
		([s._him, s._her][i] as Actor).blend(1.0, s._apart[i], s._kissing[i])
		([s._him, s._her][i] as Node3D).position = s._kissing[i][0]
	for bone: String in ["shin", "foot"]:          # his right leg is the one next to her left leg
		var gap: float = s._her.joint(bone + "_l").x - s._him.joint(bone + "_r").x
		_check(gap > 0.14, "L04 giac mo: %s cua hai nguoi khong dinh nhau (%.2f m)" % [bone, gap])
	for i in 2:
		([s._him, s._her][i] as Actor).blend(0.0, s._apart[i], s._kissing[i])
		([s._him, s._her][i] as Node3D).position = s._apart[i][0]
	var view: SeatedView = s._view
	var box: Node = s._box
	await _until(func() -> bool: return box.is_playing())
	await _frames(40)
	_check(not view.controls_enabled and absf(view.yaw_deg() - 90.0) < 25.0, "L04: dang noi thi camera khoa, quay sang Kaine (%.0f do)" % view.yaw_deg())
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
	var lips: float = s._him.mouth_position().distance_to(s._her.mouth_position())
	await _hear_until(box, "Hôn em đi")
	await _frames(90)
	var kiss: float = s._him.mouth_position().distance_to(s._her.mouth_position())
	_check(lips > 0.1 and kiss < 0.01, "ac mong: 'Hon em di' thi moi cham moi (%.3f -> %.3f m)" % [lips, kiss])
	await _hear(box)
	await _until(func() -> bool: return s._truck.visible)
	var rush := 0
	while s._cover.color != Color.WHITE and rush < 600:
		rush += 1
		await process_frame
	_check(rush < 75, "ac mong: xe tai lao toi trong %.1f giay" % (rush / 60.0))
	_check(absf(view.yaw_deg()) < 1.0 and s.find_children("*", "AudioStreamPlayer", false, false).any(func(p: AudioStreamPlayer) -> bool: return p.stream.resource_path.ends_with("truck_crash.wav") and p.volume_db == 0.0), "ac mong: man hinh trang cung luc voi tieng dam to nhat")
	await _until(func() -> bool: return not s._truck.visible)
	_check(absf(view.yaw_deg()) < 1.0 and s._cover.modulate.a == 1.0, "ac mong: quay len, xe tai lao toi, man hinh toi")
	await _until(func() -> bool: return box.is_playing())
	_check(s._kaine.visible and not s._lovers.visible and view.position.x > 0.3 and s._world == s._roadside, "tinh day: Kaine van lai, Beatrice o ghe phu")
	_check(s._outfit_line() == JSON.parse_string(FileAccess.get_file_as_string("res://data/ch1/outfits.json"))["options"][2]["kaine_line"], "Kaine noi dung cau theo bo da chon")
	await _hear(box)
	await _until(func() -> bool: return s.speed == 0.0)
	var alice: Actor = s._alice
	_check(alice.global_position.distance_to(Vector3(4.9 - 2.45, 0.15 - 0.28, 1.35)) < 0.05, "xe dung canh Alice")
	var door := s._car.find_child("door_rear_r", true, false) as Node3D
	await _until(func() -> bool: return door.rotation.y > 1.2)
	_check(alice.global_position.x > 1.2, "cua sau mo khi Alice con o ngoai")
	await _until(func() -> bool: return box.is_playing())
	var hips := alice.to_global(alice._bone_at("hips"))
	_check(door.rotation.y < 0.01 and absf(hips.x) < 0.4 and hips.z > 0.9 and hips.z < 1.3, "Alice ngoi ghe sau, cua da dong")
	await _frames(40)
	_check(not view.controls_enabled and absf(view.yaw_deg() - 120.0) < 15.0, "ba nguoi tren xe: mot goc rong thay ca Kaine va Alice (%.0f do)" % view.yaw_deg())
	await _hear(box)
	_check(_state.choices.get("ch1_day1_anger") == "stay_silent" and _state.choices.get("ch1_day1_outfit") == "red_top", "lua chon tren xe va trang phuc deu duoc luu")


## Plays until this line is on the screen.
func _hear_until(box: Node, text: String) -> void:
	for i in 300:
		if box.is_playing() and text in box._text_label.text:
			return
		await _key(KEY_E)
	_check(false, "khong thay cau '%s'" % text)


## Text of the first line that zooms in on someone, or of a line after it. K edits the words, so they are not written here.
func _zoomed(file: String, part: String, who: String, after: int = 0) -> String:
	var box: GDScript = load("res://scripts/dialogue/dialogue_box.gd")
	var lines: Array = box.load_parts(box.DIR + file)[part]
	for i in lines.size():
		if lines[i].get("zoom", "") == who:
			return lines[i + after]["text"]
	_check(false, "%s/%s: khong co cau nao quay sang %s" % [file, part, who])
	return ""


func _test_dinner() -> void:
	var s := current_scene
	var people: Dictionary = s._people
	await _until(func() -> bool: return s._box.is_playing())
	await _frames(40)
	var camera := root.get_camera_3d()
	var size := camera.get_viewport().get_visible_rect().size
	_check(camera == s._view._camera and not s._view.controls_enabled, "L05: ngoi ban an, camera khoa")
	_check(people["Kaine"].position.z > s.TABLE.z and s.EYE.z > s.TABLE.z, "L05: Kaine va Beatrice ngoi cung mot ben")
	_check(people["Alice"].position.z < s.TABLE.z and absf(people["Alice"].position.z - people["Mẹ"].position.z) < 0.1, "L05: Alice ngoi canh me, ben kia ban")
	for who: String in people:
		var at := camera.unproject_position(people[who].head_position())
		_check(at.x > size.x * 0.08 and at.x < size.x * 0.92 and at.y > size.y * 0.05 and at.y < size.y * 0.7, "L05: thay %s trong goc rong" % who)
	var wide: float = s._view.yaw_deg()
	await _hear_until(s._box, _zoomed("ch1_day1_dinner.json", "dinner", "Alice"))
	await _frames(60)
	_check(_looks_at(people["Alice"].head_position()) < 3.0, "L05: nghi ve Alice thi camera quay sang Alice")
	await _hear_until(s._box, _zoomed("ch1_day1_dinner.json", "dinner", "Alice", 1))
	await _frames(40)
	_check(absf(s._view.yaw_deg() - wide) < 2.0 and camera.fov > 74.0, "L05: cau sau ve lai goc rong")
	await _hear(s._box)


func _test_home() -> void:
	var s := current_scene
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._alice.get_parent() == s and s._alice.visible and s._kaine.visible, "ve nha: Alice van ngoi ghe sau")
	await _hear(s._box)
	await _until(func() -> bool: return s.speed == 0.0)
	_check(s._alice.visible, "ve nha: xe dung roi Alice moi xuong")
	await _until(func() -> bool: return not s._alice.visible)
	_check(s._alice.position.x > 7.0 and not s._engine.playing, "ve nha: Alice di khuat vao hem, xe chua no may")
	await _until(func() -> bool: return s._box.is_playing())
	await _hear_until(s._box, _zoomed("ch1_day1_home.json", "after_alice", "Kaine"))
	await _frames(60)
	_check(_looks_at(s._kaine.head_position()) < 3.0, "ve nha: camera quay sang Kaine")
	await _hear(s._box)
	await _until(func() -> bool: return s._engine.playing)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s.speed == 0.0 and absf(s._travelled - s.HOME_STOP) < 0.05 and not s._alice.visible, "ve nha: dung o doan pho khac, chi con hai nguoi")
	var before: Vector3 = s._kaine.head_position()
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._cover.modulate.a == 1.0 and s._box.layer > s._cover.get_parent().layer, "ve nha: cau nghi cuoi hien tren nen den")
	var eye: Vector3 = s._view.eye_position()
	var gap: float = s._kaine.head_position().distance_to(eye)
	_check(gap < before.distance_to(eye) - 0.15, "ve nha: Kaine nghieng lai gan (con %.2f m)" % gap)
	await _hear(s._box)


## Degrees between the middle of the picture and a point.
func _looks_at(point: Vector3) -> float:
	var camera := root.get_camera_3d()
	return rad_to_deg((point - camera.global_position).angle_to(-camera.global_basis.z))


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
