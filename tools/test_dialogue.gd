extends SceneTree
## Headless test for the dialogue files and DialogueBox. Plays every part of every file with real key presses.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_dialogue.gd
##
## Exit code 0 = every check passed.

var _box: Node
var _failed := 0
var _checks := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var state := root.get_node("GameState")
	var script: GDScript = load("res://scripts/dialogue/dialogue_box.gd")
	_box = script.new()
	root.add_child(_box)
	for file in Array(DirAccess.get_files_at(script.DIR)).filter(func(f: String) -> bool: return f.ends_with(".json")):
		var parts: Dictionary = script.load_parts(script.DIR + file)
		_check(not parts.is_empty(), "%s: doc duoc" % file)
		for part: String in parts:
			await _play_part(file, part, parts[part], state)
	_check(not script._valid_lines([{"who": "Kaine"}]) and not script._valid_lines([{"choice": {"id": "x"}}]), "dong thieu chu hoac lua chon thieu muc thi bi tu choi")
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


## Once per option, so that every answer is heard.
func _play_part(file: String, part: String, lines: Array, state: Node) -> void:
	var choice := {}
	for line: Dictionary in lines:
		choice = line.get("choice", choice)
		_check(line.has("choice") or _box.COLORS.has(line["who"]) or line["who"] == "???", "%s/%s: nguoi noi co mau rieng" % [file, part])
	for pick in maxi(1, choice.get("options", []).size()):
		state.choices = {}
		var heard: Array[String] = []
		var count_line := func(_line: Dictionary) -> void:
			heard.append(_box._text_label.text)
		_box.line_shown.connect(count_line)
		var done := [false]
		var run := func() -> void:
			await _box.play(lines, {"outfit": "CAU THEO TRANG PHUC"})
			done[0] = true
		run.call()
		var presses := 0
		while not done[0] and presses < 200:
			presses += 1
			if _box._panel.is_open():
				await _key(KEY_ESCAPE)
				_check(_box._panel.is_open(), "%s/%s: Esc khong bo qua duoc lua chon" % [file, part])
				await _key(KEY_1 + pick as Key)
				continue
			var before := heard.size()
			if _box._box.visible:
				_check(_box._text_label.get_line_count() <= 2, "%s/%s: '%s' vua hop thoai" % [file, part, heard[-1]])
			await _key(KEY_E)
			_check(heard.size() <= before + 1, "%s/%s: mot phim chi qua mot dong" % [file, part])
		_box.line_shown.disconnect(count_line)
		var wanted := _count(lines, pick)
		_check(done[0] and not _box.is_playing() and heard.size() == wanted, "%s/%s: di het %d/%d dong" % [file, part, heard.size(), wanted])
		_check("{" not in "".join(heard), "%s/%s: khong con cho trong chua dien" % [file, part])
		if not choice.is_empty():
			_check(state.choices.get(choice["id"]) == choice["options"][pick]["id"], "%s/%s: luu lua chon '%s'" % [file, part, state.choices.get(choice["id"])])


func _count(lines: Array, pick: int) -> int:
	var n := 0
	for line: Dictionary in lines:
		n += _count(line["choice"]["options"][pick].get("lines", []), pick) if line.has("choice") else 1
	return n


func _key(code: Key) -> void:
	for down: bool in [true, false]:
		var key := InputEventKey.new()
		key.keycode = code
		key.physical_keycode = code
		key.pressed = down
		Input.parse_input_event(key)
		await process_frame
		await process_frame


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])
