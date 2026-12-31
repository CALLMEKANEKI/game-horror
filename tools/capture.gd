extends SceneTree
## Screenshots of a real scene from chosen camera positions. Not part of the game. Never use --headless.
##
## godot_console --path . -s res://tools/capture.gd --fixed-fps 30 -- --scene=res://scenes/locations/l03_kaine_apartment.tscn
##     --out=blender/previews/p1 --shot=spawn:8.8,5.6,1.6:6.5,2.5,1.2
##     --sweep=tv:8.0,3.2,1.6:8.0,1.0,1.6:9.9,2.1,1.35:30
##
## Coordinates are Blender metres (x, y, z), the same numbers as in locs_ch*.py.
## --shot=name:camera:target           one PNG
## --sweep=name:from:to:target:frames  one PNG per frame while the camera moves

const SETTLE_FRAMES := 8

var _camera: Camera3D


func _initialize() -> void:
	_run()


func _run() -> void:
	var scene_path := ""
	var out := ""
	var jobs: Array[PackedStringArray] = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scene="):
			scene_path = a.substr(8)
		elif a.begins_with("--out="):
			out = a.substr(6)
		elif a.begins_with("--shot="):
			var p := a.substr(7).split(":")
			if p.size() == 3:
				jobs.append(PackedStringArray([p[0], p[1], p[1], p[2], "1"]))
			else:
				return _fail("bad " + a)
		elif a.begins_with("--sweep="):
			var p := a.substr(8).split(":")
			if p.size() == 5:
				jobs.append(p)
			else:
				return _fail("bad " + a)
	if scene_path == "" or out == "" or jobs.is_empty():
		return _fail("need --scene, --out and at least one --shot or --sweep")
	await process_frame
	if change_scene_to_file(scene_path) != OK:
		return _fail("cannot open " + scene_path)
	await process_frame
	await process_frame
	_camera = root.get_camera_3d()
	if _camera == null:
		return _fail("scene has no camera")
	var viewer := _camera.get_parent() as Node3D
	viewer.set_physics_process(false)
	viewer.set_process_unhandled_input(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for job in jobs:
		var count := maxi(int(job[4]), 1)
		for i in count:
			var t := 0.0 if count == 1 else float(i) / float(count - 1)
			var eye := _vec(job[1]).lerp(_vec(job[2]), t)
			viewer.global_position = eye - Vector3(0.0, 1.6, 0.0)  # rain follows the player
			_camera.look_at_from_position(eye, _vec(job[3]))
			for f in (SETTLE_FRAMES if i == 0 else 1):
				await process_frame
			await RenderingServer.frame_post_draw
			var suffix := "" if count == 1 else "_%02d" % i
			var path := "%s_%s%s.png" % [out, job[0], suffix]
			if root.get_texture().get_image().save_png(path) != OK:
				return _fail("cannot write " + path)
		print("CAPTURE: ", out, "_", job[0], " x", count)
	quit(0)


## Blender (x, y, z) to Godot (x, z, -y).
func _vec(text: String) -> Vector3:
	var p := text.split_floats(",")
	if p.size() != 3:
		push_error("capture: bad position " + text)
		return Vector3.ZERO
	return Vector3(p[0], p[2], -p[1])


func _fail(message: String) -> void:
	push_error("capture: " + message)
	quit(1)
