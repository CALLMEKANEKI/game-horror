extends SceneTree
## Headless test for the two-storey L05: walks the real player up and down the stairs and through every room.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_stairs.gd [-- --scene=<location id>]
##
## Exit code 0 = every check passed. Coordinates are Blender metres, as in blender/scripts/locs_ch1.py.

const HEADROOM := 2.1
const UP := 3.75
const STAIRS: Array[Vector2] = [Vector2(7.6, 2.4), Vector2(7.6, 6.9), Vector2(8.8, 6.9), Vector2(8.8, 2.4)]
## Walks: start height, points.
const GROUND: Dictionary[String, Array] = {
	"phong khach": [Vector2(6.4, 2.0), Vector2(3.0, 2.0)],
	"phong gia dinh": [Vector2(6.25, 4.0), Vector2(6.25, 8.0), Vector2(3.0, 8.0)],
	"bep va goc an sang": [Vector2(6.25, 9.2), Vector2(8.3, 9.9), Vector2(11.5, 9.9), Vector2(11.9, 8.1), Vector2(10.4, 8.0), Vector2(10.4, 5.2)],
	"phong an": [Vector2(8.4, 1.7), Vector2(9.9, 1.7), Vector2(9.9, 0.6), Vector2(13.5, 0.6)],
}
const UPPER: Dictionary[String, Array] = {
	"khoang mo": [Vector2(6.25, 2.7), Vector2(3.0, 2.7)],
	"phong Beatrice": [Vector2(8.3, 1.7), Vector2(11.0, 1.9), Vector2(11.0, 4.0), Vector2(13.0, 3.8)],
	"wc Beatrice": [Vector2(11.6, 4.0), Vector2(11.6, 6.3)],
	"phong bo me": [Vector2(6.25, 7.0), Vector2(3.5, 7.0)],
	"wc bo me": [Vector2(1.3, 7.4), Vector2(1.3, 9.6)],
	"phong Alice": [Vector2(6.25, 8.2), Vector2(8.2, 8.2), Vector2(11.5, 8.4)],
	"wc Alice": [Vector2(10.6, 10.0), Vector2(8.2, 10.0)],
}

var _player: CharacterBody3D
var _lowest := 99.0
var _step := 0.0
var _failed := 0
var _checks := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var id := "l05_parents_house"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scene="):
			id = a.substr(8)
	await process_frame
	change_scene_to_file("res://scenes/locations/%s.tscn" % id)
	for i in 3:
		await physics_frame
	_player = root.get_camera_3d().get_parent() as CharacterBody3D
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

	for sprint: bool in [false, true]:
		var way := "chay" if sprint else "di"
		_place(STAIRS[0], 0.0)
		_check(await _follow(STAIRS, sprint), "%s len cau thang, khong ket" % way)
		_check(absf(_player.global_position.y - UP) < 0.05, "%s len: dung o tang 2 (%.2f m)" % [way, _player.global_position.y])
		var back: Array[Vector2] = STAIRS.duplicate()
		back.reverse()
		_check(await _follow(back, sprint), "%s xuong cau thang, khong ket" % way)
		_check(absf(_player.global_position.y) < 0.05, "%s xuong: dung o tang 1 (%.2f m)" % [way, _player.global_position.y])
	_check(_lowest >= HEADROOM, "khoang dau o cau thang thap nhat %.2f m (can %.2f)" % [_lowest, HEADROOM])
	_check(_step < 0.10, "di muot: moi nhip doi do cao nhieu nhat %.3f m" % _step)

	for door: Node in current_scene.find_children("door_*", "", true, false):
		if door is Door and not (door as Door).locked:
			(door as Door).interact(_player)
	for i in 50:
		await physics_frame
	for floor_rooms: Array in [[GROUND, 0.0], [UPPER, UP]]:
		for room: String in floor_rooms[0]:
			var points: Array[Vector2] = []
			points.assign(floor_rooms[0][room])
			_place(points[0], floor_rooms[1])
			_check(await _follow(points, false) and absf(_player.global_position.y - floor_rooms[1]) < 0.05, "vao duoc %s" % room)
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


func _place(at: Vector2, height: float) -> void:
	_player.global_position = Vector3(at.x, height + 0.03, -at.y)
	_player.velocity = Vector3.ZERO


## Walks from point to point. False when the player does not get there in time.
func _follow(points: Array[Vector2], sprint: bool) -> bool:
	var space := _player.get_world_3d().direct_space_state
	for point in points:
		var left := 400
		while Vector2(_player.global_position.x, -_player.global_position.z).distance_to(point) > 0.15:
			left -= 1
			if left == 0:
				Input.action_release("move_forward")
				Input.action_release("sprint")
				print("    dung lai o (%.2f, %.2f, %.2f), dang toi %s" % [_player.global_position.x, -_player.global_position.z, _player.global_position.y, point])
				return false
			_player.look_at(Vector3(point.x, _player.global_position.y, -point.y))
			Input.action_press("move_forward")
			if sprint:
				Input.action_press("sprint")
			var before := _player.global_position.y
			await physics_frame
			_step = maxf(_step, absf(_player.global_position.y - before))
			var from := _player.global_position + Vector3.UP
			var ray := PhysicsRayQueryParameters3D.create(from, from + Vector3.UP * 4.0, 1, [_player.get_rid()])
			var hit := space.intersect_ray(ray)
			if not hit.is_empty():
				_lowest = minf(_lowest, (hit["position"] as Vector3).y - _player.global_position.y)
	Input.action_release("move_forward")
	Input.action_release("sprint")
	return true


func _check(ok: bool, text: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print(("  ok   " if ok else "  LOI  ") + text)
