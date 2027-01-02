extends "res://scripts/ch1_b/evening_drive.gd"
## Chapter 1, day 1, after the dinner: Alice gets out where she was picked up, then Kaine brings Beatrice home and kisses her.
## Same car and same street as evening_drive.gd. Flag "home_done" ends the day.

const HOME_LINES := "res://data/dialogue/ch1_day1_home.json"
## Metres along L08 (the car starts at START_Z): where Beatrice lives, well before the place where Alice stood.
const HOME_FROM := 28.0
const HOME_STOP := 78.0
## Alice, from the car: across the pavement, along it, and into the gap between two houses. Metres from the driver's seat.
const ALICE_WAY: Array[Vector3] = [Vector3(2.7, 0.0, 0.6), Vector3(2.7, 0.0, -10.6), Vector3(7.6, 0.0, -10.6)]
const ALICE_SPEED := 1.45
## Kaine leaning over: how far his hips move towards her, spine aside, chest round and forward (degrees).
const KISS_SLIDE := Vector3(0.30, 0.05, -0.02)
const KISS_BEND := Vector3(30.0, -48.0, 8.0)
const KISS_SECONDS := 3.0
## Beatrice comes a little towards him.
const MEET_HIM := Vector3(-0.10, 0.0, 0.0)


func _play_story() -> void:
	_alice.reparent(self)
	_seat_alice()
	var lines := DialogueBox.load_parts(HOME_LINES)
	if not lines.has_all(["drop_alice", "after_alice", "goodnight", "kiss"]):
		_finish()
		return
	await _drop_alice(lines)
	await _bring_beatrice_home(lines)
	_finish()


func _finish() -> void:
	GameState.set_flag("home_done")


func _drop_alice(lines: Dictionary) -> void:
	_talk.people = {"Kaine": _kaine, "Alice": _alice}
	_stop_at = START_Z - (ALICE_SPOT.z - DOOR_TO_ALICE)
	_enter_street(_roadside, 0.0)
	await _wait(1.5)
	await _box.play(lines["drop_alice"])
	if speed > 0.0:
		await stopped
	_engine.stop()
	_view.controls_enabled = false
	await _view.turn_to(-118.0, -4.0, 1.2)
	var door := _car.find_child("door_rear_r", true, false) as Node3D
	_sound("car_door_open")
	await _swing(door, 72.0, 0.7)
	await _get_out()
	_swing(door, 0.0, 0.35)
	_sound("car_door_close")
	await _walk_away()
	await _wait(0.8)
	await _box.play(lines["after_alice"])
	_engine.play()
	await _wait(0.6)
	_drive_off()
	_view.controls_enabled = true
	_view.turn_to(0.0, -2.0, 1.2)
	await _wait(2.5)
	await _fade(1.0, 1.2)


## The way she got in, backwards.
func _get_out() -> void:
	var seated := _alice.capture()
	var turn := _alice.rotation.y
	_alice.position = Vector3(1.62, PAVEMENT - FLOOR_HEIGHT, DOOR_TO_ALICE)
	_alice.play("idle")
	_alice.animation.seek(0.0, true)
	var standing := _alice.capture()
	_alice.animation.pause()
	await _slide(standing, seated, PI / 2.0, turn, 1.0, 0.0)


func _walk_away() -> void:
	_alice.play("walk")
	_alice.animation.speed_scale = ALICE_SPEED / 1.15
	for point in ALICE_WAY:
		var target := Vector3(point.x, _alice.position.y, point.z)
		var from := _alice.position
		var way := target - from
		var turn := _alice.rotation.y
		var turn_to := atan2(way.x, way.z)
		var step := func(metres: float) -> void:
			_alice.position = from + way.normalized() * metres
			_alice.rotation.y = lerp_angle(turn, turn_to, smoothstep(0.0, 0.6, metres))
			_view.look_at_point(_alice.head_position(), 0.0)
		var walk := create_tween()
		walk.tween_method(step, 0.0, way.length(), way.length() / ALICE_SPEED)
		_kaine.look_toward(to_global(target) + Vector3.UP * 1.5, 1.5)
		await walk.finished
	_alice.visible = false


func _bring_beatrice_home(lines: Dictionary) -> void:
	_left_at = INF
	_stop_at = HOME_STOP
	_enter_street(_roadside, HOME_FROM)
	_sit_in("cam_passenger", -3.0)
	_kaine.look_toward(_kaine.head_position() + Vector3(0.0, 0.0, -5.0), 0.0)
	await _wait(0.5)
	await _fade(0.0, 1.2)
	if speed > 0.0:
		await stopped
	_engine.stop()
	_kaine.look_toward(_view.eye_position(), 0.8)
	await _wait(0.4)
	await _box.play(lines["goodnight"])
	await _kiss()
	_box.layer = _cover.get_parent().layer + 1      # the last thought stands on the black screen
	await _wait(1.0)
	await _box.play(lines["kiss"])


## He leans over to her. The screen is black before he touches her.
func _kiss() -> void:
	_view.controls_enabled = false
	_view.look_at_point(_kaine.head_position(), 0.6)
	await _wait(0.8)
	var from := _kaine.capture()
	var eye := _view.position
	_kaine.position += KISS_SLIDE
	_kaine.bend(KISS_BEND.x, KISS_BEND.y, KISS_BEND.z)
	_kaine.look_toward(_view.eye_position() + MEET_HIM, 0.0)
	_kaine.turn_head(0.0, 0.0, -14.0)
	_kaine.reach("r", _kaine.to_local(Vector3(0.02, 0.48, -0.12)))       # leans on the seat between them
	_kaine.reach("l", _kaine.to_local(Vector3(0.10, 0.70, -0.34)))       # the other hand comes towards her
	var to := _kaine.capture()
	var step := func(t: float) -> void:
		_kaine.blend(t, from, to)
		_kaine.position = (from[0] as Vector3).lerp(to[0], t)
		_view.position = eye + MEET_HIM * t
		_view.look_at_point(_kaine.head_position(), 0.0)
	step.call(0.0)
	_sound("seat_rustle", -16.0)
	var lean := create_tween()
	lean.tween_method(step, 0.0, 1.0, KISS_SECONDS).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await _wait(KISS_SECONDS * 0.55)
	await _fade(1.0, KISS_SECONDS * 0.40)   # like closing her eyes
	_sound("kiss")
	await _wait(1.3)
