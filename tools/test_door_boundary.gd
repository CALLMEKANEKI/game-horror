extends SceneTree
## Headless test for the shared door and the L08 boundary. Drives the real player with real input actions.
##
## godot_console --headless --path . --fixed-fps 60 -s res://tools/test_door_boundary.gd [-- --only=doors|homes|office|boundary]
## homes and office are the two halves of doors, to run at the same time.
##
## Exit code 0 = every check passed. The boundary is also tested switched off: the player must fall then, otherwise
## the test itself is blind.

const TICKS := 60

var _player: CharacterBody3D
var _failed := 0
var _checks := 0


func _initialize() -> void:
	_run()


func _run() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = a.substr(7)
	await process_frame
	if only in ["", "doors", "homes"]:
		await _open_scene("l03_kaine_apartment")
		await _test_door("door_bedroom")
		await _test_locked("door_bedroom")
		await _test_door("door_bathroom")
		await _open_scene("beatrice_room", "ch1_b")
		await _test_door("door_front")
		await _test_door("door_bath")
		await _test_locked("door_front")
	if only in ["", "doors", "office"]:
		await _open_scene("l01_office")
		await _test_door("door_restroom")
		await _test_door("door_meeting")
		for i in range(1, 5):
			await _test_door("door_stall%d" % i)
		_check((current_scene.get_node("door_front") as Door).locked, "door_front L01: khoa san")
		await _test_locked("door_front")
		await _test_to_scene()
	if only in ["", "boundary"]:
		await _test_boundary()
	print("KET QUA: %d kiem tra, %d loi" % [_checks, _failed])
	quit(1 if _failed > 0 else 0)


func _check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failed += 1
	print("%s %s" % ["DAT " if ok else "LOI ", what])


func _open_scene(id: String, folder: String = "locations") -> void:
	print("--- ", id)
	_release()
	change_scene_to_file("res://scenes/%s/%s.tscn" % [folder, id])
	await _ticks(3)
	_player = root.get_camera_3d().get_parent() as CharacterBody3D
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _ticks(n: int) -> void:
	for i in n:
		await physics_frame


func _release() -> void:
	for a in ["move_forward", "sprint"]:
		Input.action_release(a)


func _place(pos: Vector3, look: Vector3) -> void:
	_release()
	_player.global_position = Vector3(pos.x, 0.05, pos.z)
	_player.velocity = Vector3.ZERO
	var d := look - pos
	_player.rotation.y = atan2(-d.x, -d.z)
	(root.get_camera_3d()).rotation.x = -0.35
	await _ticks(15)


func _walk(pos: Vector3, look: Vector3, seconds: float, sprint: bool) -> Vector3:
	await _place(pos, look)
	Input.action_press("move_forward")
	if sprint:
		Input.action_press("sprint")
	await _ticks(int(seconds * TICKS))
	_release()
	await _ticks(2)
	return _player.global_position


## Opens or closes and returns the number of physics ticks until the leaf stops.
func _swing(door: Door) -> int:
	door.interact(_player)
	var n := 0
	while door.is_moving() and n < 200:
		await _ticks(1)
		n += 1
	return n


func _flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)


func _label() -> String:
	for n in current_scene.find_children("*", "Label", true, false):
		if (n as Label).text != "":
			return (n as Label).text
	return ""


func _test_door(id: String) -> void:
	var door := current_scene.get_node(id) as Door
	var shape := door.get_node("Shape") as CollisionShape3D
	var middle := _flat(shape.global_position)              # centre of the doorway
	var along := _flat(door.global_basis.x) * signf(shape.position.x)
	var across := _flat(door.global_basis.z)
	if _blocked(middle + across * 3.0):
		across = -across                                    # work from the side with room to step back
	var near := {1.0: _stand(middle, across), -1.0: _stand(middle, -across)}
	var cubicle: bool = near[-1.0] < 0.7                    # a toilet right behind the door: fewer places to stand
	var closed_yaw := door.rotation.y
	var width := (shape.shape as BoxShape3D).size.x

	for side: float in [1.0, -1.0]:
		var end: Vector3 = await _walk(middle + across * side * near[side], middle, 2.0, true)
		_check((end - middle).dot(across) * side > 0.3, "%s dong: chan nguoi chay tu phia %+d" % [id, int(side)])

	await _place(middle + across * 0.9, middle)
	_check(_label() == "[E] Mở cửa", "%s dong: loi nhac '%s'" % [id, _label()])
	var press := InputEventAction.new()
	press.action = "interact"
	press.pressed = true
	Input.parse_input_event(press)
	var n := 0
	while not door.is_open and n < 10:
		await _ticks(1)
		n += 1
	_check(door.is_open, "%s: bam E thi mo" % id)
	n = 0
	while door.is_moving() and n < 200:
		await _ticks(1)
		n += 1
	_check(absi(n - 30) <= 1, "%s: mo het trong %.3f giay" % [id, n / 60.0])
	_check(is_equal_approx(absf(wrapf(door.rotation.y - closed_yaw, -PI, PI)), PI / 2.0), "%s: goc mo 90 do" % id)
	await _place(middle + across * 3.0, middle)           # out of the way, or the door refuses to close
	n = await _swing(door)
	_check(absi(n - 30) <= 1, "%s: dong het trong %.3f giay" % [id, n / 60.0])
	_check(is_equal_approx(door.rotation.y, closed_yaw), "%s: dong ve dung vi tri" % id)

	# Standing still anywhere around the door while it opens and closes: nobody may be moved.
	var worst := 0.0
	var stuck := 0
	var spots := 0
	for i: float in [-0.35, -0.1, 0.0, 0.1, 0.35]:
		for j: float in [-0.9, -0.6, -0.36, 0.0, 0.36, 0.6, 0.9]:
			for open_first: bool in [false, true]:
				await _set_open(door, open_first, middle, across)
				await _place(middle + along * i * width + across * j, middle)
				if door.is_solid() and _inside(door):
					continue                                  # cannot stand here with the door in this state
				var from := _player.global_position
				if _blocked(from):
					continue
				spots += 1
				await _swing(door)
				await _ticks(20)
				worst = maxf(worst, _flat(_player.global_position - from).length())
				var free := await _can_leave()
				if not free and cubicle and not door.is_open:   # shut in a cubicle: the door must let the player out again
					await _swing(door)
					free = await _can_leave()
				if not free:
					stuck += 1
	_check(spots >= (15 if cubicle else 30), "%s: thu %d cho dung sat cua" % [id, spots])
	_check(worst < 0.005, "%s: nguoi dung yen bi day toi da %.4f m" % [id, worst])
	_check(stuck == 0, "%s: %d cho bi ket" % [id, stuck])

	# Through the open door, both ways, walking and running.
	await _set_open(door, true, middle, across)
	_check(door.is_solid(), "%s mo: canh cua van can nguoi" % id)
	for sprint: bool in [false, true]:
		for side: float in [1.0, -1.0]:
			var end: Vector3 = await _walk(middle + across * side * near[side], middle, 0.7 if not sprint else 0.45, sprint)
			_check((end - middle).dot(across) * side < -0.5, "%s mo: di qua tu phia %+d, %s" % [id, int(side), "chay" if sprint else "di bo"])

	await _test_closing(door, id, middle, along, across, width)
	for i in 15:
		door.interact(_player)
		await _ticks(4)
	await _ticks(60)
	_check(not door.is_moving() and door.is_solid(), "%s: bam E lien tuc 15 lan van on dinh" % id)
	await _set_open(door, false, middle, across)


## The leaf must never pass through the player while it closes: someone standing in its way, or running into it.
func _test_closing(door: Door, id: String, middle: Vector3, along: Vector3, across: Vector3, width: float) -> void:
	var worst := 1.0
	var pushed := 0.0
	var spots := 0
	var held := 0
	var resumed := 0
	var closest := 1.0
	for i: float in [-0.3, 0.0, 0.3]:
		for j: float in [-0.8, -0.55, -0.3, -0.15, 0.0, 0.15, 0.3, 0.55, 0.8]:
			await _set_open(door, true, middle, across)
			await _place(middle + along * i * width + across * j, middle + across * 3.0)
			if _gap(door) < 0.0 or _blocked(_player.global_position):
				continue
			spots += 1
			var from := _player.global_position
			door.interact(_player)
			for t in 90:
				await _ticks(1)
				worst = minf(worst, _gap(door))
			pushed = maxf(pushed, _flat(_player.global_position - from).length())
			if door.is_moving():
				held += 1
				closest = minf(closest, _gap(door))
				await _place(middle + across * 3.0, middle)
				await _ticks(35)
				if not door.is_moving() and not door.is_open:
					resumed += 1
	_check(spots >= 9 and worst > -0.005, "%s: dong khi co nguoi dung o %d cho, canh lan vao nguoi %.3f m" % [id, spots, maxf(-worst, 0.0)])
	_check(pushed < 0.005, "%s: dong khi co nguoi, day toi da %.4f m" % [id, pushed])
	_check(held >= 1 and held < spots, "%s: %d cho vuong thi dung cho, %d cho khong vuong thi dong het" % [id, held, spots - held])
	_check(closest > 0.0, "%s: luc dung cho, canh cach nguoi it nhat %.3f m" % [id, closest])
	_check(resumed == held, "%s: nguoi tranh ra thi tu dong tiep %d/%d lan" % [id, resumed, held])

	await _set_open(door, true, middle, across)
	await _place(middle, middle + across)
	door.interact(_player)
	await _ticks(10)
	var paused := door.rotation.y
	await _ticks(120)
	_check(not door.is_open and is_equal_approx(door.rotation.y, paused), "%s: dung giua o cua 2 giay, cua dung yen, khong mo nguoc lai" % id)
	var walked := await _walk(middle, middle + across * 3.0, 0.5, false)
	_check(_flat(walked - middle).length() > 0.8, "%s: dang dung cho thi nguoi van buoc ra duoc" % id)
	await _set_open(door, false, middle, across)
	_check(door.is_solid(), "%s: dong xong thi can nguoi" % id)

	worst = 1.0
	var runs := 0
	var inner := _stand(middle, -across)
	for side: float in [1.0, -1.0]:
		var start := inner if side < 0.0 and inner < 0.7 else 1.6      # cubicle: from the free spot in front of the toilet
		for i: float in [-0.25, 0.0, 0.25]:
			for wait in [0, 5, 10, 15, 20, 25]:
				await _set_open(door, true, middle, across)
				var lane := middle + along * i * width
				if _blocked(lane + across * side * start):          # placed inside a prop, the player would be thrown out of the room
					continue
				await _place(lane + across * side * start, lane)
				if _blocked(_player.global_position) or _gap(door) < 0.0:
					continue
				runs += 1
				door.interact(_player)
				for t in 70:
					if t == wait:
						Input.action_press("move_forward")
						Input.action_press("sprint")
					await _ticks(1)
					worst = minf(worst, _gap(door))
				_release()
	_check(runs >= 15 and worst > -0.02, "%s: %d lan chay vao cua dang dong, canh lan vao nguoi %.3f m" % [id, runs, maxf(-worst, 0.0)])


## Some direction must lead 0.5 m away from here.
func _can_leave() -> bool:
	var free := false
	for turn in 8:
		var p := _player.global_position
		_player.rotation.y = turn * PI / 4.0
		Input.action_press("move_forward")
		await _ticks(20)
		_release()
		free = free or _flat(_player.global_position - p).length() > 0.5
		_player.global_position = p
		_player.velocity = Vector3.ZERO
	return free


## How far from the doorway there is room to stand on this side, 1 m at most.
func _stand(middle: Vector3, dir: Vector3) -> float:
	for d: float in [1.0, 0.9, 0.8, 0.7, 0.6, 0.5]:
		if not _blocked(middle + dir * d):
			return d
	return 0.4


## Steps out of the way and leaves the door fully open or fully closed.
func _set_open(door: Door, open: bool, middle: Vector3, across: Vector3) -> void:
	await _place(middle + across * 3.0, middle)
	if door.is_open != open:
		door.interact(_player)
	var n := 0
	while door.is_moving() and n < 200:
		await _ticks(1)
		n += 1
	await _ticks(5)


## Free space between the player's body and the leaf, by plain geometry. Negative = the leaf is inside the player.
func _gap(door: Door) -> float:
	var shape := door.get_node("Shape") as CollisionShape3D
	var half := (shape.shape as BoxShape3D).size / 2.0
	var p := shape.global_transform.affine_inverse() * _player.global_position
	var d := Vector2(maxf(absf(p.x) - half.x, 0.0), maxf(absf(p.z) - half.z, 0.0))
	return d.length() - 0.3


func _inside(door: Door) -> bool:
	return door._is_character_inside()


## True when the player stands in a wall or a prop, so the spot says nothing about the door.
func _blocked(pos: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.29
	capsule.height = 1.5
	q.shape = capsule
	q.transform.origin = pos + Vector3(0.0, 0.95, 0.0)
	q.collision_mask = 1
	q.exclude = [_player.get_rid()]
	return not _player.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _test_locked(id: String) -> void:
	var door := current_scene.get_node(id) as Door
	var middle := _flat((door.get_node("Shape") as CollisionShape3D).global_position)
	var across := _flat(door.global_basis.z)
	door.locked = true
	await _place(middle + across * 0.9, middle)
	var yaw := door.rotation.y
	door.interact(_player)
	await _ticks(5)
	_check(_label() == "Đã khóa", "cua khoa: man hinh hien '%s'" % _label())
	await _ticks(60)
	_check(is_equal_approx(door.rotation.y, yaw) and not door.is_open, "cua khoa: khong mo")
	await _ticks(60)
	_check(_label() == "[E] Mở cửa", "cua khoa: sau 2 giay lai hien '%s'" % _label())
	var end := await _walk(middle + across, middle, 2.0, true)
	_check((end - middle).dot(across) > 0.3, "cua khoa: van chan nguoi")
	door.locked = false


func _test_to_scene() -> void:
	var door := (load("res://scenes/shared/door.tscn") as PackedScene).instantiate() as Door
	door.setup({"to_scene": "res://scenes/locations/l03_kaine_apartment.tscn", "angle": 90})
	current_scene.add_child(door)
	door.position = Vector3(0.0, -20.0, 0.0)
	door.interact(_player)
	await _ticks(45)
	_check(current_scene != null and current_scene.scene_file_path.ends_with("l03_kaine_apartment.tscn"), "to_scene: mo xong thi sang canh moi")


func _test_boundary() -> void:
	await _open_scene("l08_roadside_alice")
	var limit := Vector2(7.2, 32.0)
	var starts := [_player.global_position, Vector3(0, 0, 30), Vector3(0, 0, -30), Vector3(5.5, 0, 28), Vector3(-5.5, 0, -28), Vector3(5.0, 0, 0)]
	var lowest := 0.0
	var far := Vector2.ZERO
	var touched := {}
	for start: Vector3 in starts:
		for i in 16:
			_player.global_position = Vector3(start.x, 0.3, start.z)
			_player.velocity = Vector3.ZERO
			_player.rotation.y = i * PI / 8.0
			Input.action_press("move_forward")
			Input.action_press("sprint")
			for t in 14 * TICKS:
				await physics_frame
				var p := _player.global_position
				lowest = minf(lowest, p.y)
				far = Vector2(maxf(far.x, absf(p.x)), maxf(far.y, absf(p.z)))
				if absf(p.x) > limit.x - 0.4:
					touched["dong" if p.x > 0.0 else "tay"] = true
				if absf(p.z) > limit.y - 0.4:
					touched["nam" if p.z > 0.0 else "bac"] = true
			_release()
	_check(lowest > -0.2, "bien L08: %d lan chay, thap nhat y = %.3f m" % [starts.size() * 16, lowest])
	_check(far.x < limit.x and far.y < limit.y, "bien L08: xa nhat x = %.2f, z = %.2f (gioi han %.1f, %.1f)" % [far.x, far.y, limit.x, limit.y])
	_check(touched.size() == 4, "bien L08: da cham ca 4 phia %s" % str(touched.keys()))

	var off := 0
	for n in current_scene.find_children("Boundary*", "StaticBody3D", true, false):
		(n as StaticBody3D).collision_layer = 0
		off += 1
	await _place(Vector3(0, 0, 30), Vector3(0, 0, 60))
	Input.action_press("move_forward")
	Input.action_press("sprint")
	await _ticks(6 * TICKS)
	_release()
	_check(off == 4 and _player.global_position.y < -1.0, "doi chung: tat %d tuong bien thi roi (y = %.1f)" % [off, _player.global_position.y])
