extends SceneTree
## The nightmare (scripts/ch1_b/nightmare.gd) with real key presses. In the chase a bot turns the view.
## right = all of it to the end, wrong and slow = GAME OVER, skip = "Bỏ qua" in the warning.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_nightmare.gd [-- --only=right|wrong|slow|skip] [--out=<folder for pictures, without --headless>]
##
## Exit code 0 = every check passed.

const SCENE := "res://scenes/ch1_b/nightmare.tscn"
const TURNS := "RRLRRLRRL"                     # table in docs/script/CH1-DAY2-3.md
const TURN_SPEED := 6.0                        # radians per second
const LIMIT := 60 * 60                         # frames

var _checks := 0
var _failed := 0
var _out := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.substr(7)
		elif a.begins_with("--out="):
			_out = a.substr(6)
	for part: String in ["right", "wrong", "slow", "skip"]:
		if only in ["", part]:
			change_scene_to_file(SCENE)
			await scene_changed
			root.get_node("GameState").flags.clear()
			if part != "skip":
				await _start()
			await call("_test_" + part)
			_hold(KEY_W, false)
			_hold(KEY_SHIFT, false)
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


## The warning, the window, the arm and what the figure says, until the run begins.
func _start() -> void:
	var heard: Array[String] = []
	await _warning()
	await _picture("canh_bao")
	await _key(KEY_1)
	var letters := 0
	current_scene._box.line_shown.connect(func(line: Dictionary) -> void: heard.append(line["text"]))
	for i in LIMIT:
		if current_scene._running:
			break
		if current_scene._box.is_playing():
			if heard.size() in [2, 6] and _out != "" and not current_scene._box._is_line_complete():
				await _frames(40)
				await _picture("thoai_%d" % heard.size())
			await _key(KEY_E)
		elif current_scene._hud._prompt_label.text == "[E] Khâu":
			letters += 1
			await _picture("tay_%d" % letters)
			await _key(KEY_E)
			await _frames(6)
			_check(_shown_letters() == letters, "bam E lan %d: tay co %d chu" % [letters, letters])
			await _frames(50)
			await _picture("tay_%d_sau" % letters)
		await process_frame
	_check(letters == 4, "khau dung 4 lan (%d)" % letters)
	_check(heard.size() == 9 and heard[-1] == "TAO KHÔNG CHO PHÉP.", "nghe du 9 cau (%d)" % heard.size())
	_check(current_scene._running and current_scene._player.controls_enabled, "het thoai thi chay duoc")
	await _frames(3)
	_check("Shift" in _hint(), "co nhac giu Shift")


func _test_right() -> void:
	var s := current_scene
	_check(s._turns.size() == 9 and s._points.size() == 11, "du 9 nga re")
	for i in 9:
		var before: Vector3 = (s._points[i + 1] - s._points[i]).normalized()
		var after: Vector3 = (s._points[i + 2] - s._points[i + 1]).normalized()
		_check(("R" if before.cross(after).y < 0.0 else "L") == TURNS[i], "nga %d re dung huong trong kich ban" % (i + 1))
	var read := {}
	var closest := [99.0]
	var frames := await _race(func() -> Vector3:
		if s._thought.text != "":
			read[s._thought.text] = true
		if s._leg > 0:
			closest[0] = minf(closest[0], s._player.global_position.distance_to(s._alice.global_position))
		return _next_point())
	_check(s._ending == "escaped", "chay dung ca 9 nga thi thoat (%s, %.1f giay, bong den gan nhat %.1f m)" % [s._ending, frames / 60.0, closest[0]])
	_check(read.size() == 9, "phu de hien du 9 cau (%d)" % read.size())
	await _test_room()


## Walks to the rope, presses E, hears the second figure, and is woken by it.
func _test_room() -> void:
	var s := current_scene
	_check(s._player.controls_enabled and not s._alice.visible, "toi phong: di lai duoc, bong den mat")
	s._player.look_at(Vector3(s._points[9].x, s._player.global_position.y, s._points[9].z))
	_hold(KEY_W, true)
	await _frames(60)
	_check(s._player.global_position.x < s._points[10].x + 0.9, "khong quay lai hanh lang duoc")
	for i in 300:
		if s._player.current_prompt() != "":
			break
		s._player.look_at(Vector3(s._rope.position.x, s._player.global_position.y, s._rope.position.z))
		await physics_frame
	_hold(KEY_W, false)
	_check(s._player.current_prompt() == "Nhấn [E] để kết thúc", "toi gan day thi co loi nhac (%s)" % s._player.current_prompt())
	await _picture("phong")
	await _key(KEY_E)
	_check(not s._player.controls_enabled, "bam E thi het dieu khien")
	await _frames(95)
	await _picture("phong_day")
	var heard: Array[String] = []
	s._box.line_shown.connect(func(line: Dictionary) -> void: heard.append(line["text"]))
	for i in LIMIT:
		if s._box.is_playing():
			if heard.size() == 3:
				await _frames(50)
				await _picture("phong_kaine")
			await _key(KEY_E)
		if heard.size() == 6 and not s._box.is_playing():
			break
		await process_frame
	_check(heard.size() == 6 and heard[-1] == "Kaine?", "bong Kaine noi du 6 cau (%d)" % heard.size())
	_check(not _done(), "chua het canh truoc khi bong den lao toi")
	var near := 9.0
	for i in 600:
		near = minf(near, _flat(s._kaine.global_position).distance_to(_flat(s._player.global_position)))
		if i in [90, 160, 181, 186]:
			await _picture("lao_%d" % i)
		if _done():
			break
		await process_frame
	_check(near < 0.5, "bong den lao sat mat (%.2f m)" % near)
	_check(_done() and s._black.modulate.a == 1.0, "man hinh den, dat co nightmare_done")


func _test_skip() -> void:
	await _warning()
	await _key(KEY_2)
	await _frames(5)
	_check(_done() and not current_scene._running and current_scene._arm == null, "bam Bo qua thi het ngay, khong thay gi")


func _warning() -> void:
	for i in 300:
		if current_scene._box._panel.is_open():
			break
		await process_frame
	_check(current_scene._box._panel.is_open() and current_scene._black.modulate.a == 1.0 and current_scene._box._panel.layer > current_scene._black.get_parent().layer, "co canh bao tren nen den truoc khi vao")
	await _frames(5)


func _done() -> bool:
	return root.get_node("GameState").get_flag("nightmare_done")


func _shown_letters() -> int:
	var mesh: MeshInstance3D = current_scene._arm.find_children("*", "MeshInstance3D", true, false)[0]
	return int((mesh.get_surface_override_material(0).get_shader_parameter("albedo_tex") as Texture2D).resource_path.get_basename().right(1))


## Every wrong way is a dead end, and each of them ends the run.
func _test_wrong() -> void:
	var s := current_scene
	for turn: int in [0, 2, 8]:
		await _race(func() -> Vector3:
			if s._leg < turn or _flat(s._player.global_position).distance_to(_flat(s._points[turn + 1])) > 1.0 and s._leg == turn:
				return _next_point()
			var way: Vector3 = (s._points[turn + 2] - s._points[turn + 1]).normalized()
			return s._points[turn + 1] - way * 4.0)
		_check(s._ending == "lost", "re sai o nga %d thi bi bat (%s)" % [turn + 1, s._ending])
		await _lose_and_retry()


func _test_slow() -> void:
	var s := current_scene
	_hold(KEY_W, true)                          # without Shift
	var frames := 0
	while s._running and frames < LIMIT:
		frames += 1
		await process_frame
	_hold(KEY_W, false)
	_check(s._ending == "slow", "khong giu Shift thi bi duoi kip (%s, %.1f giay)" % [s._ending, frames / 60.0])
	await _lose_and_retry()
	frames = 0
	while s._running and frames < LIMIT:
		frames += 1
		await process_frame
	_check(s._ending == "slow", "dung yen thi bi bat (%.1f giay)" % (frames / 60.0))


## GAME OVER comes up, E starts again at the beginning.
func _lose_and_retry() -> void:
	var s := current_scene
	_check(not s._player.controls_enabled, "  bi bat thi khong dieu khien duoc")
	for i in LIMIT:
		if s._caption.text != "":
			break
		if i in [40, 50, 56, 62, 80] and _out != "":
			await _picture("dam_%d" % i)
		await process_frame
	_check(s._caption.text.begins_with("GAME OVER") and s._black.modulate.a > 0.99, "  man hinh den, chu GAME OVER")
	await _picture("game_over")
	await _key(KEY_E)
	for i in 300:
		if s._running:
			break
		await process_frame
	await _frames(2)
	_check(s._running and s._leg == 0 and s._player.controls_enabled, "  bam E thi chay lai tu dau")
	_check(_flat(s._player.global_position).distance_to(_flat(s._points[0])) < 0.5 and s._blood.color.a == 0.0, "  dung lai cho cu, het mau tren man hinh")


## Runs to the point that `target` gives, until the run is over. Returns the frames it took.
func _race(target: Callable) -> int:
	_hold(KEY_SHIFT, true)
	_hold(KEY_W, true)
	var frames := 0
	while current_scene._running and frames < LIMIT:
		var player: CharacterBody3D = current_scene._player
		var way: Vector3 = target.call() - player.global_position
		player.rotation.y = rotate_toward(player.rotation.y, atan2(-way.x, -way.z), TURN_SPEED / 60.0)
		frames += 1
		if _out != "" and frames in [60, 205, 228, 420]:
			await _picture("chay_%d" % frames)
		await physics_frame
	_hold(KEY_W, false)
	_hold(KEY_SHIFT, false)
	return frames


## The next corner; close to it already the one after it.
func _next_point() -> Vector3:
	var s := current_scene
	var leg: int = s._leg
	if leg < s._points.size() - 2 and _flat(s._player.global_position).distance_to(_flat(s._points[leg + 1])) < 0.9:
		leg += 1
	return s._points[leg + 1]


func _hint() -> String:
	return current_scene._hud._prompt_label.text


static func _flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func _hold(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)


func _key(code: Key) -> void:
	for pressed: bool in [true, false]:
		_hold(code, pressed)
		await _frames(3)


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _picture(id: String) -> void:
	if _out == "":
		return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [_out, id])


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])
