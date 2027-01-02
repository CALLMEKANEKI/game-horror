class_name Blows
extends RefCounted
## Slap, kick and fall, made of key poses between which Actor.blend() moves. The feet stay where they stand.
## Both people must stand in front of each other on the same floor, see SLAP_DISTANCE and KICK_DISTANCE:
##     await Blows.slap(alice, beatrice)
##     await Blows.slap(father, alice, true)      # so hard that she ends on the floor

const SLAP_DISTANCE := 0.62
const KICK_DISTANCE := 0.92
## Seconds of the swing that hits. Shorter = harder.
const SWING := 0.11
const KICK_SWING := 0.14
const FALL := 0.50


## `who` hits the left cheek of `other` with the open right hand. `other` ends with a hand on the cheek, the face turned away.
## fells: a much louder blow, `other` is thrown to the floor.
static func slap(who: Actor, other: Actor, fells: bool = false) -> void:
	var stand := _stand(who)
	var wind := _pose(who, func() -> void:
		_chest(who, -34.0, -2.0)
		_plant_hips(who, Vector3(-0.03, -0.015, -0.04))
		who.reach("r", _up(who, -0.58, 0.50, -0.14))
		who.reach("l", _up(who, 0.22, 0.22, 0.20)))
	var cheek := who.to_local(other.head_position()) + Vector3(-0.085, -0.045, -0.02)
	var hit := _pose(who, func() -> void:
		_chest(who, 20.0, 6.0)
		_plant_hips(who, Vector3(0.02, -0.02, 0.07))
		who.grip("r", cheek, Vector3(0.20, 0.55, 0.80), Vector3(1.0, 0.0, -0.25), 6.0)
		who.reach("l", _up(who, 0.32, 0.18, 0.02)))
	var through := _pose(who, func() -> void:
		_chest(who, 46.0, 8.0)
		_plant_hips(who, Vector3(0.03, -0.02, 0.08))
		who.reach("r", _up(who, 0.24, 0.72, 0.42))
		who.reach("l", _up(who, 0.32, 0.14, -0.08)))

	var calm := _stand(other)
	var struck := _pose(other, func() -> void:
		_chest(other, -20.0, 2.0)
		_plant_hips(other, Vector3(-0.05, -0.02, -0.03))
		other.turn_head(-46.0, 8.0, 14.0))
	var hurt := _pose(other, func() -> void:
		_chest(other, -16.0, 12.0)
		_plant_hips(other, Vector3(-0.03, -0.03, -0.02))
		other.turn_head(-34.0, 20.0, 6.0)
		var at := other.to_local(other.mouth_position())
		other.grip("l", at + Vector3(0.055, 0.035, -0.02), Vector3(-0.35, 0.90, -0.10), Vector3(-0.70, 0.0, -0.70), 14.0))

	await _move(who, stand, wind, 0.38, Tween.EASE_OUT)
	await who.get_tree().create_timer(0.07, false).timeout
	await _move(who, wind, hit, SWING, Tween.EASE_IN)
	if fells:
		Sfx.play(other, "slap_hard", 0.0)
	else:
		Sfx.play_at(other, "slap", 2.0)
	_move(other, calm, struck, 0.09, Tween.EASE_OUT)
	await _move(who, hit, through, 0.13, Tween.EASE_OUT)
	if fells:
		_move(who, through, stand, 1.1, Tween.EASE_IN_OUT)
		await fall(other, struck)
		return
	await who.get_tree().create_timer(0.35, false).timeout
	_move(other, struck, hurt, 0.55, Tween.EASE_IN_OUT)
	await _move(who, through, stand, 0.75, Tween.EASE_IN_OUT)


## `who` kicks `other` in the stomach with the right foot. `other` folds up and falls.
static func kick(who: Actor, other: Actor) -> void:
	var stand := _stand(who)
	var raise := _pose(who, func() -> void:
		_chest(who, 10.0, 10.0)
		_plant_hips(who, Vector3(0.07, -0.03, -0.02), "l")
		_foot(who, "r", Vector3(-0.09, 0.50, 0.02), Vector3(0.0, -0.75, 0.65))
		who.reach("l", _up(who, 0.42, 0.42, 0.22))
		who.reach("r", _up(who, -0.46, 0.36, -0.14)))
	var belly := who.to_local(other.joint("spine"))
	var hit := _pose(who, func() -> void:
		_chest(who, -12.0, -20.0)
		_plant_hips(who, Vector3(0.07, -0.03, 0.10), "l")
		_foot(who, "r", Vector3(-0.03, belly.y - 0.06, belly.z - 0.21), Vector3(0.0, 0.85, 0.50))
		who.reach("l", _up(who, 0.48, 0.48, 0.10))
		who.reach("r", _up(who, -0.50, 0.44, -0.20)))

	var calm := _stand(other)
	var folded := _pose(other, func() -> void:
		_chest(other, 0.0, 34.0)
		_plant_hips(other, Vector3(0.0, -0.10, -0.20))
		other.turn_head(0.0, -14.0)
		other.reach("l", _up(other, 0.06, 0.20, 0.20, -0.20))
		other.reach("r", _up(other, -0.06, 0.24, 0.20, -0.20)))

	await _move(who, stand, raise, 0.34, Tween.EASE_OUT)
	await _move(who, raise, hit, KICK_SWING, Tween.EASE_IN)
	Sfx.play_at(other, "kick", 3.0)
	_back(who, hit, raise, stand)
	await _move(other, calm, folded, 0.16, Tween.EASE_OUT)
	await fall(other, folded)


## From `from` (or from standing) backwards to the floor: sitting on one hip, propped on the right arm, the head down.
static func fall(other: Actor, from: Array = []) -> void:
	if from.is_empty():
		from = _stand(other)
	var h := other._hips_height
	var down := _pose(other, func() -> void:
		_shift(other, "hips", Vector3(0.0, 0.14 - h, -0.62))
		other._turn("hips", Vector3.RIGHT, -26.0)
		_chest(other, -10.0, 16.0)
		_foot(other, "l", Vector3(0.14, 0.09, 0.08), Vector3(0.1, 0.1, 1.0))
		_foot(other, "r", Vector3(-0.12, 0.07, 0.16), Vector3(-0.1, 0.3, 1.0))
		other.turn_head(0.0, 14.0)
		other.reach("l", Vector3(0.34, 0.05, -0.80))
		other.reach("r", Vector3(-0.34, 0.05, -0.82)))
	var rest := _pose(other, func() -> void:
		_shift(other, "hips", Vector3(0.0, 0.13 - h, -0.62))
		other._turn("hips", Vector3.UP, 22.0)
		other._turn("hips", Vector3.BACK, 10.0)
		_chest(other, 12.0, 26.0)
		_foot(other, "l", Vector3(0.20, 0.07, -0.22), Vector3(0.5, -0.1, 0.8))
		_foot(other, "r", Vector3(0.05, 0.07, -0.06), Vector3(0.6, 0.0, 0.8))
		other.turn_head(0.0, 22.0)
		other.reach("r", Vector3(-0.36, 0.06, -0.52))
		other.reach("l", other.to_local(other.joint("spine")) + Vector3(0.02, 0.04, 0.15)))
	await _move(other, from, down, FALL, Tween.EASE_IN)
	Sfx.play_at(other, "body_fall", 3.0)
	await other.get_tree().create_timer(0.25, false).timeout
	await _move(other, down, rest, 0.9, Tween.EASE_IN_OUT)


static func _back(who: Actor, hit: Array, raise: Array, stand: Array) -> void:
	await _move(who, hit, raise, 0.26, Tween.EASE_IN_OUT)
	await _move(who, raise, stand, 0.45, Tween.EASE_IN_OUT)


# ---------------------------------------------------------------- poses
static func _stand(who: Actor) -> Array:
	who.animation.play("idle")
	who.animation.seek(0.0, true)
	who.animation.stop(true)
	return who.capture()


## Builds a pose on top of the standing one and puts the actor back to where it was.
static func _pose(who: Actor, build: Callable) -> Array:
	var before := who.capture()
	who.blend(0.0, _stand(who), before)
	build.call()
	var out := who.capture()
	who.blend(0.0, before, before)
	return out


static func _move(who: Actor, a: Array, b: Array, seconds: float, ease: Tween.EaseType) -> void:
	var tween := who.create_tween()
	tween.tween_method(who.blend.bind(a, b), 0.0, 1.0, seconds).set_trans(Tween.TRANS_QUAD).set_ease(ease)
	await tween.finished


static func _chest(who: Actor, yaw: float, pitch: float) -> void:
	who._turn("spine", Vector3.UP, yaw * 0.4)
	who._turn("spine", Vector3.RIGHT, pitch * 0.5)
	who._turn("chest", Vector3.UP, yaw * 0.6)
	who._turn("chest", Vector3.RIGHT, pitch * 0.5)
	who._turn("neck", Vector3.UP, -yaw * 0.7)


## A point given from the hips of the standing body: x aside, y up, z ahead. z_hips: the hips have moved by this much.
static func _up(who: Actor, x: float, y: float, z: float, z_hips: float = 0.0) -> Vector3:
	return Vector3(x, who._hips_height + y * 0.9, z + z_hips)


static func _shift(who: Actor, bone: String, by: Vector3) -> void:
	var index := who.skeleton.find_bone(bone)
	var pose := who.skeleton.get_bone_global_pose(index)
	pose.origin += by
	who.skeleton.set_bone_global_pose(index, pose)


## Moves the hips and bends the legs, so that the feet named in `sides` stay on their spot.
static func _plant_hips(who: Actor, by: Vector3, sides: String = "lr") -> void:
	var feet: Dictionary[String, Transform3D] = {}
	for side in sides:
		feet[side] = who.skeleton.get_bone_global_pose(who.skeleton.find_bone("foot_" + side))
	_shift(who, "hips", by)
	for side: String in feet:
		who._reach("thigh_" + side, "shin_" + side, "foot_" + side, feet[side].origin, Vector3(0.0, 0.0, 1.0))
		var index := who.skeleton.find_bone("foot_" + side)
		who.skeleton.set_bone_global_pose(index, Transform3D(feet[side].basis, who.skeleton.get_bone_global_pose(index).origin))


## Ankle to a point, toes towards `toes`.
static func _foot(who: Actor, side: String, at: Vector3, toes: Vector3) -> void:
	who._reach("thigh_" + side, "shin_" + side, "foot_" + side, at, Vector3(0.0, 1.0, 0.7))
	who._aim("foot_" + side, "toe_" + side, toes)
