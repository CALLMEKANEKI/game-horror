extends SceneTree
## Bathroom of both apartments with real key presses: the player stands in front of each thing, looks at it and presses E.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_bathroom.gd [-- --out=<folder for pictures, without --headless>]
##
## Exit code 0 = every check passed.

## scene, then Blender x, y where the player stands: tap and mirror, toilet, outside behind the wall
const ROOMS := [
	["res://scenes/ch1_b/beatrice_room.tscn", Vector2(2.6, -2.72), Vector2(3.3, -2.35), Vector2(1.6, -2.45)],
	["res://scenes/locations/l03_kaine_apartment.tscn", Vector2(8.25, 6.5), Vector2(7.3, 6.85), Vector2(9.65, 6.5)],
]

var _checks := 0
var _failed := 0
var _out := ""


func _initialize() -> void:
	_run()


func _run() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.substr(6)
	for room: Array in ROOMS:
		change_scene_to_file(room[0])
		await scene_changed
		await _test_room(room[0].get_file().get_basename(), room[1], room[2], room[3])
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


func _test_room(id: String, sink: Vector2, toilet: Vector2, outside: Vector2) -> void:
	var player: CharacterBody3D = current_scene._player
	var bathroom: Node = current_scene._bathroom

	for thing: String in ["interact_bath_sink", "interact_bath_mirror"]:
		await _look(player, outside, thing, 0.0)
		_check(not _prompt() in ["[E] Rửa tay", "[E] Soi gương"], "%s: khong bam xuyen tuong (%s)" % [id, _prompt()])

	await _look(player, sink, "interact_bath_sink", -0.10)
	_check(_prompt() == "[E] Rửa tay", "%s: loi nhac '%s'" % [id, _prompt()])
	await _key(KEY_E)
	_check(bathroom._water.visible and bathroom._sounds["water_tap"].playing, "%s: nuoc chay, co tieng" % id)
	await _picture(id + "_rua")
	await _key(KEY_E)
	_check(bathroom._sounds.size() == 1 and bathroom._water.visible, "%s: bam E lan nua khi nuoc dang chay thi khong loi" % id)
	bathroom._sounds["water_tap"].stop()
	bathroom._sounds["water_tap"].finished.emit()
	_check(not bathroom._water.visible, "%s: het tieng thi nuoc tat" % id)

	await _look(player, sink, "interact_bath_mirror", 0.0)
	_check(_prompt() == "[E] Soi gương", "%s: loi nhac '%s'" % [id, _prompt()])
	await _key(KEY_E)
	_check(bathroom._box.is_playing() and not player.controls_enabled and _prompt() == "", "%s: soi guong hien suy nghi, dung yen, an loi nhac" % id)
	await _frames(90)
	await _picture(id + "_guong")
	for i in 20:
		if bathroom._box.is_playing():
			await _key(KEY_E)
	_check(not bathroom._box.is_playing() and player.controls_enabled and _prompt() == "[E] Soi gương", "%s: doc xong thi di lai duoc" % id)

	await _look(player, toilet, "interact_bath_toilet", 0.0)
	_check(_prompt() == "[E] Xả nước", "%s: loi nhac '%s'" % [id, _prompt()])
	await _key(KEY_E)
	_check(bathroom._sounds["toilet_flush"].playing, "%s: xa nuoc co tieng" % id)
	await _picture(id + "_xa")


func _look(player: CharacterBody3D, at: Vector2, id: String, lower: float) -> void:
	var target: Vector3 = (current_scene.get_node(id) as Node3D).global_position + Vector3.UP * lower
	player.global_position = Vector3(at.x, 0.05, -at.y)
	player.velocity = Vector3.ZERO
	var way := target - (player.global_position + Vector3.UP * 1.6)
	player.rotation.y = atan2(-way.x, -way.z)
	root.get_camera_3d().rotation.x = atan2(way.y, Vector2(way.x, way.z).length())
	await _frames(20)
	_check(player.global_position.distance_to(Vector3(at.x, 0.0, -at.y)) < 0.1, "%s: dung duoc truoc %s" % [current_scene.name, id])


func _prompt() -> String:
	return current_scene._hud._prompt_label.text


func _picture(name: String) -> void:
	if _out != "":
		await _frames(2)
		root.get_texture().get_image().save_png("%s/%s.png" % [_out, name])


func _key(code: Key) -> void:
	for pressed: bool in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
		await _frames(3)


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])
