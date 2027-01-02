extends SceneTree
## Headless test for Chapter 1 after day 1: saving, going on, days 2 and 3, to the end of the chapter.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_chapter1.gd
##
## Exit code 0 = every check passed.

const MENU := "res://scenes/location_menu.tscn"
const ROOM := "res://scenes/ch1_b/beatrice_room.tscn"
const FLASHBACK_1 := "res://scenes/ch1_b/flashback_1.tscn"
const FLASHBACK_2 := "res://scenes/ch1_b/flashback_2.tscn"
const DRINKS := "res://scenes/ch1_b/kai_drinks.tscn"
const SAVE := "user://save_test_ch1.json"
const LOCKED_LINE := "anh ấy bảo không thích mình mang như thế này"

var _flow: Node
var _state: Node
var _failed := 0
var _checks := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	_flow = root.get_node("StoryFlow")
	_state = root.get_node("GameState")
	_state.save_path = SAVE
	await _test_saves()
	await _resume("flashback_1", "stay_silent")
	await _test_flashback_1()
	await _until_step("day2_morning")
	await _test_day(2, "stay_silent")
	await _test_flashback_2()
	await _test_nightmare()
	await _until_step("day3_morning")
	await _test_day(3, "stay_silent")
	await _test_drinks()
	await _test_end()
	await _resume("day2_morning", "speak_up")
	await _hear_start(2, "speak_up")
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


func _test_saves() -> void:
	for text: String in ["", "{", "[]", '{"step": "day2_morning"}', '{"step": "x", "day": 1, "chapter": 1, "flags": {}, "choices": {}}', '{"step": "day2_morning", "day": "2", "chapter": 1, "flags": {}, "choices": {}}']:
		_write(text)
		_check(_flow.saved_step() == -1, "save hong '%s': bo qua" % text.left(24))
	await _open(MENU)
	_check(current_scene.find_child("Continue", true, false) == null, "menu: khong co save thi khong co nut choi tiep")
	for day: int in [1, 2, 3]:
		await _open(MENU)
		_state.set_flag("old_flag")
		(current_scene.find_child("Day%d" % day, true, false) as Button).pressed.emit()
		await _until_step("l02_morning" if day == 1 else "day%d_morning" % day)
		await _until(func() -> bool: return current_scene._box.is_playing())
		_check(_state.current_day == day and current_scene._day == day and current_scene.scene_file_path == ROOM and _state.flags.is_empty(), "menu: nut NGAY %d vao sang ngay %d, co cu da xoa" % [day, day])
	await _resume("day2_morning", "stay_silent")
	_check(_state.choices.get("ch1_day1_anger") == "stay_silent" and _state.flags.get("drive_done") == true, "choi tiep: co va lua chon con nguyen")


## Puts the player at a step the way a save does, then presses the button in the menu.
func _resume(step: String, anger: String) -> void:
	_write(JSON.stringify({"chapter": 1, "day": 1, "step": step, "flags": {"drive_done": true, "door_front": true}, "choices": {"ch1_day1_anger": anger, "ch1_day1_outfit": "lace"}}))
	await _open(MENU)
	var button := current_scene.find_child("Continue", true, false) as Button
	_check(button != null, "menu: co nut '%s'" % (button.text if button != null else ""))
	button.pressed.emit()
	await _until_step(step)


func _test_day(day: int, anger: String) -> void:
	var s := current_scene
	_check(s.scene_file_path == ROOM and _state.current_day == day, "ngay %d: bat dau o L02" % day)
	_check(_state.read_save().get("step") == "day%d_morning" % day, "ngay %d: da tu luu" % day)
	await _hear_start(day, anger)
	var door := s.get_node("door_front") as Door
	_check(door.locked, "ngay %d: chua thay do thi cua khoa" % day)
	_press("interact_wardrobe")
	await _frames(3)
	await _hear(s._box)
	var panel: ChoicePanel = s._panel
	_check(panel.is_open() and panel._options.size() == 4, "ngay %d: bang co 4 bo" % day)
	for i in 3:
		await _key(KEY_1 + i as Key)
		_check(panel.is_open() and panel._texts[i].text == LOCKED_LINE and not _state.choices.has("ch1_day%d_outfit" % day), "ngay %d: bo %d bi khoa, hien dung cau" % [day, i + 1])
	var size := root.get_visible_rect().size
	var list := panel._root.get_child(0).get_child(0) as Control
	_check(list.size.y <= size.y, "ngay %d: bang vua man hinh (%d/%d)" % [day, list.size.y, size.y])
	await _key(KEY_ESCAPE)
	_check(door.locked, "ngay %d: bam bo bi khoa roi thoat thi cua van khoa" % day)
	_press("interact_wardrobe")
	await _frames(3)
	await _hear(s._box)
	await _key(KEY_4)
	_check(_state.choices.get("ch1_day%d_outfit" % day) == "modest" and not door.locked, "ngay %d: chon bo kin dao thi cua mo duoc" % day)
	_press("interact_mirror")
	await _frames(3)
	_check(s._mirror.is_open() and String(s._mirror._who.name) == "beatrice_modest", "ngay %d: guong thay beatrice_modest" % day)
	await _key(KEY_E)
	_press("door_front")
	await _until_step("day%d_work" % day)
	await _until(func() -> bool: return "[CHỜ K THIẾT KẾ]" in _flow._label.text)
	_check(_flow._black.modulate.a > 0.99, "ngay %d: ban ngay hien '%s'" % [day, _flow._label.text.replace("\n", " ")])


## Played through in test_nightmare. Here: it comes after flashback 2, it is saved, and it can be skipped.
func _test_nightmare() -> void:
	await _until_step("nightmare")
	await _until(func() -> bool: return current_scene._box != null and current_scene._box._panel.is_open())
	_check(_state.read_save().get("step") == "nightmare" and _state.current_day == 2, "ac mong: la buoc rieng, da tu luu")
	await _frames(40)
	await _key(KEY_2)
	_check(_state.flags.get("nightmare_done") == true and _state.choices.get("ch1_nightmare") == "skip", "ac mong: bo qua duoc")


func _wake() -> void:
	var s := current_scene
	_check(s._player.seated and s._player.eye_position().y < 1.0 and not s._player.controls_enabled, "ngay 3: tinh day dang nam tren giuong")
	await _until(func() -> bool: return s._box.is_playing())
	_check(_line() == "(Lại là cơn ác mộng này.)", "ngay 3: nghi '%s'" % _line())
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(not s._player.seated and absf(s._player.eye_position().y - 1.65) < 0.1, "ngay 3: ngoi day, dung canh giuong (mat cao %.2f m)" % s._player.eye_position().y)


func _hear_start(day: int, anger: String) -> void:
	await _frames(5)
	if day == 3:
		await _wake()
	await _frames(40)
	_check(current_scene._box.is_playing(), "ngay %d: co cau mo dau" % day)
	await _key(KEY_E)
	await _key(KEY_E)
	await _frames(3)
	if day == 2:
		_check(current_scene._box.is_playing() and ("im lặng" in _line()) == (anger == "stay_silent"), "ngay 2: da im lang thi nghi '%s'" % _line())
	await _hear(current_scene._box)


func _test_flashback_1() -> void:
	await _until(func() -> bool: return not _flow._busy and current_scene.scene_file_path == FLASHBACK_1)
	var s := current_scene
	_check(s._player.global_position.y > 3.7 and not s._player.controls_enabled, "FB1: bat dau o phong Beatrice tang 2")
	await _until(func() -> bool: return s._box.is_playing())
	await _hear(s._box)
	_check(s._player.controls_enabled and s._black.modulate.a == 0.0, "FB1: nghi xong thi di duoc")
	s._use("cup")
	await _frames(5)
	_check(not _state.flags.has("flashback_1_done"), "FB1: chua nghe len thi chua ket thuc duoc")
	# down the real stairs: gallery, east flight, landing, west flight, hall, corridor, kitchen
	(s.get_node("door_beatrice") as Door).interact(s._player)
	await _frames(45)
	for point: Vector2 in [Vector2(8.8, 1.75), Vector2(8.8, 6.9), Vector2(7.6, 6.9), Vector2(7.6, 2.4), Vector2(6.25, 2.6), Vector2(6.25, 9.2), Vector2(8.0, 9.9)]:
		if not await _walk(s, point):
			break
	_check(s._beat == s.Beat.LISTENING, "FB1: di bo tu phong xuong toi bep thi canh nghe len tu chay")
	await _until(func() -> bool: return s._box.is_playing())
	await _frames(40)
	var size := root.get_visible_rect().size
	for who: String in s._people:
		var at := root.get_camera_3d().unproject_position(s._people[who].head_position())
		_check(at.x > size.x * 0.1 and at.x < size.x * 0.9 and at.y > 0.0 and at.y < size.y * 0.68, "FB1: thay mat %s, tren khung thoai" % who)
	var space := (s._player as Node3D).get_world_3d().direct_space_state
	var ray := PhysicsRayQueryParameters3D.create(s._player.eye_position(), s._people["alice_diner"].head_position(), 1, [s._player.get_rid()])
	_check(space.intersect_ray(ray).is_empty(), "FB1: khong co tuong che giua mat Beatrice va Alice")
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._people["alice_diner"].visible and not s._people["father_past"].visible and not s._people["mother_past"].visible, "FB1: bo me di roi, con Alice ngoi lai")
	await _hear(s._box)
	_check(s._beat == s.Beat.WATER and s._player.controls_enabled, "FB1: di lai duoc de lay nuoc")
	_press("interact_cup")
	await _until(func() -> bool: return s._box.is_playing())
	await _hear(s._box)
	_check(_state.flags.get("flashback_1_done") == true, "FB1: lay nuoc, noi chuyen voi Alice xong thi het")


func _walk(s: Node, point: Vector2) -> bool:
	var player: Player = s._player
	for i in 600:
		if s._box.is_playing():
			await _hear(s._box)
		if s._beat == s.Beat.LISTENING:
			break
		if Vector2(player.global_position.x, -player.global_position.z).distance_to(point) < 0.15:
			Input.action_release("move_forward")
			return true
		player.look_at(Vector3(point.x, player.global_position.y, -point.y))
		Input.action_press("move_forward")
		await physics_frame
	Input.action_release("move_forward")
	_check(s._beat == s.Beat.LISTENING, "FB1: toi duoc %s" % point)
	return false


func _test_flashback_2() -> void:
	await _until_step("flashback_2")
	await _until(func() -> bool: return not _flow._busy and current_scene.scene_file_path == FLASHBACK_2)
	var s := current_scene
	_check(not s._beatrice.visible and not (s._alice.find_child("Apron", true, false) as Node3D).visible, "FB2: goc nhin Beatrice, Alice khong deo tap de")
	for i in 2:                               # her thought, then the quarrel
		await _until(func() -> bool: return s._box.is_playing())
		await _hear(s._box)
	var palm := 9.0
	for i in 150:
		palm = minf(palm, s._alice.joint("hand_r").distance_to(s._beatrice.head_position()))
		await process_frame
	_check(palm < 0.25, "FB2: tay Alice toi ma Beatrice (%.2f m)" % palm)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._alice.position.distance_to(s._beatrice.position) > 1.5, "FB2: tat xong Alice lui lai")
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._father.visible and (s.get_node("door_front") as Door).is_open, "FB2: bo me mo cua vao nha")
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._alice.head_position().y < 0.9 and s._father.position.distance_to(s._alice.position) < 1.0, "FB2: Alice nga duoi san, bo dung canh")
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	_check(s._beatrice.visible and not s._alice.visible and s._view.eye_position().y < 0.9, "FB2: may chuyen sang mat Alice, thay Beatrice")
	await _hear(s._box)
	await _until(func() -> bool: return s._box.is_playing())
	var at := root.get_camera_3d().unproject_position(s._beatrice.head_position())
	var size := root.get_visible_rect().size
	_check(at.x > size.x * 0.3 and at.x < size.x * 0.7 and at.y > 0.0 and at.y < size.y * 0.65, "FB2: nu cuoi cua Beatrice o giua hinh")
	await _hear(s._box)
	await _until(func() -> bool: return _state.flags.get("flashback_2_done") == true)


func _test_drinks() -> void:
	await _until_step("l03_drinks")
	await _until(func() -> bool: return not _flow._busy and current_scene.scene_file_path == DRINKS)
	var s := current_scene
	_check(_state.current_day == 3 and root.get_camera_3d() == s._view._camera, "L03: goc nhin Kaine, ngoi tren sofa")
	_check(String(s._kai.name) == "kai_casual" and s._kai.head_position().distance_to(s._view.eye_position()) < 1.2, "L03: Kai mac kai_casual, ngoi canh")
	await _until(func() -> bool: return s._box.is_playing())
	await _frames(40)
	var at := root.get_camera_3d().unproject_position(s._kai.head_position())
	var size := root.get_visible_rect().size
	_check(absf(at.x - size.x * 0.5) < size.x * 0.1 and at.y > size.y * 0.1 and at.y < size.y * 0.6, "L03: mat Kai trong khung hinh, tren khung thoai")
	var glass: Node3D = s._kai.skeleton.find_children("*", "BoneAttachment3D", false, false)[0].get_child(0)
	await _hear(s._box)
	var nearest := 9.0
	for i in 200:
		nearest = minf(nearest, glass.global_position.distance_to(s._kai.mouth_position()))
		await process_frame
	_check(nearest < 0.10, "L03: uong, ly toi mieng (%.2f m)" % nearest)
	for who: Node3D in [s._kai, s._kaine]:
		var hips: Vector3 = who.joint("hips")
		_check(hips.y > 0.60 and hips.x > 7.70, "L03: %s ngoi tren dem, khong chim vao ghe (hong cao %.2f, cach tua %.2f m)" % [who.name, hips.y, hips.x - 7.53])
		for foot in ["foot_l", "foot_r"]:
			var at_foot: Vector3 = who.joint(foot)
			_check(at_foot.x > 8.08 and at_foot.y < 0.16, "L03: %s %s dat xuong san, truoc ghe" % [who.name, foot])
	_check(not s._news.visible and not s._kaine.visible, "L03: luc dau chua co ban tin, chua thay Kaine")
	var order: Array[String] = []
	var drinking := [false]
	s._box.line_shown.connect(func(line: Dictionary) -> void:
		order.append("%s|%s" % [line["who"], line["text"]])
		drinking[0] = s._kaine.visible and not s._view._camera.current and s._kaine.skeleton.find_children("*", "BoneAttachment3D", false, false)[0].get_child(0).global_position.distance_to(s._kaine.mouth_position()) < 0.10
		if line["who"] == "Bản tin":
			_check(s._news.visible, "L03: ban tin hien tren tivi khi doc '%s...'" % (line["text"] as String).left(20)))
	for i in 4000:
		if _flow.step_id() != "l03_drinks" or _flow._busy:
			break
		await _key(KEY_E)
	var news := order.find_custom(func(line: String) -> bool: return line.begins_with("Bản tin|"))
	var ideal := order.find_custom(func(line: String) -> bool: return line.contains("mẫu vợ lý tưởng"))
	_check(ideal >= 0 and news > ideal and news < order.size() - 4, "L03: ban tin sau doan noi ve Beatrice, roi moi ban vu an")
	_check(drinking[0] and order[-1].begins_with("Kaine|"), "L03: cau cuoi la cua Kaine, camera quay mat Kaine dang uong")
	_check(_state.flags.get("drinks_done") == true, "L03: noi het chuyen thi sang man ket")


func _test_end() -> void:
	await _until(func() -> bool: return _flow._label.text == "Hết Chương 1")
	await _until(func() -> bool: return current_scene != null and current_scene.scene_file_path == MENU)
	await _frames(5)
	_check(not _flow.is_active() and not paused and _flow._black.modulate.a == 0.0, "het Chuong 1: ve menu, man hinh sang lai")


func _line() -> String:
	return current_scene._box._text_label.text


func _write(text: String) -> void:
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	f.store_string(text)


func _until_step(id: String) -> void:
	await _until(func() -> bool: return _flow.step_id() == id and (_flow._label.text != "" or not _flow._busy))
	_check(_flow.step_id() == id, "toi buoc %s" % id)


func _until(condition: Callable) -> void:
	for i in 2400:
		if condition.call():
			return
		await process_frame
	_check(false, "doi qua lau")


func _hear(box: Node) -> void:
	for i in 300:
		if not box.is_playing():
			return
		await _key(KEY_2 if box._panel.is_open() else KEY_E)
	_check(false, "hoi thoai khong ket thuc")


func _press(id: String) -> void:
	current_scene.get_node(id).interact(root.get_camera_3d().get_parent())


func _open(path: String) -> void:
	change_scene_to_file(path)
	await scene_changed
	await _frames(3)


func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var key := InputEventKey.new()
		key.keycode = code
		key.physical_keycode = code
		key.pressed = down
		Input.parse_input_event(key)
		await _frames(3)


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])
