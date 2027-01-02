class_name Actor
extends Node3D
## A character model (assets/models/*.glb) that can play its loops, sit down and reach for things.
## The models look along +Z and share one skeleton (blender/scripts/characters.py). Every position given here is in the
## space of this node.

## Seated pose: how far the back leans back, degrees.
const SIT_LEAN := 8.0
## m/s of the walk loop at normal speed, see blender/scripts/characters.py.
const WALK_SPEED := 1.15
## The same of the run loop, which only alice_diner has.
const RUN_SPEED := 4.4
## From the head joint to the lips, and from the wrist to the crease of the palm (along the hand, out of the palm).
const MOUTH := Vector3(0.0, 0.012, 0.100)
const PALM := Vector2(0.085, 0.034)
const ELBOW := Vector3(0.5, -1.0, -0.3)
## People without a model of their own yet: the sample body in this colour. A file assets/models/<name>.glb replaces it.
const PLACEHOLDER := "body_sample"
const PLACEHOLDER_COLORS: Dictionary[String, Color] = {
	"father": Color(0.62, 0.50, 0.36),
	"mother": Color(0.72, 0.48, 0.55),
	"npc_f1": Color(0.85, 0.72, 0.45),
	"npc_f2": Color(0.60, 0.50, 0.72),
	"npc_f3": Color(0.45, 0.68, 0.60),
	"npc_m1": Color(0.90, 0.90, 0.92),
	"npc_m2": Color(0.45, 0.55, 0.75),
	"npc_m3": Color(0.55, 0.60, 0.45),
	"npc_m4": Color(0.70, 0.45, 0.40),
}

var skeleton: Skeleton3D
var animation: AnimationPlayer

var _hips_height: float = 0.93
var _head_ahead: Variant = null      # turn of the head bone when it looks straight ahead
var _head_turn: Tween
var _half_round: int = -1


static func create(model: String) -> Actor:
	var actor := Actor.new()
	actor.name = model
	var path := "res://assets/models/%s.glb" % model
	var stand_in: bool = PLACEHOLDER_COLORS.has(model) and not ResourceLoader.exists(path)
	if stand_in:
		path = "res://assets/models/%s.glb" % PLACEHOLDER
	var body := (load(path) as PackedScene).instantiate()
	Ps1Material.apply_to_tree(body)
	if stand_in:
		for mesh: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
			(mesh.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("tint", PLACEHOLDER_COLORS[model] * 1.6)
	actor.add_child(body)
	actor.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	actor.animation = body.find_children("*", "AnimationPlayer", true, false)[0]
	actor._hips_height = actor.skeleton.get_bone_global_rest(actor.skeleton.find_bone("hips")).origin.y
	return actor


## Two steps in every round of the walk and the run loop.
func _process(_delta: float) -> void:
	if animation == null or not animation.is_playing() or not animation.current_animation in ["walk", "run"]:
		_half_round = -1
		return
	var half := int(animation.current_animation_position / animation.current_animation_length * 2.0)
	if half != _half_round and is_visible_in_tree():
		Sfx.play_at(self, "footstep", -4.0, randf_range(0.85, 1.0))
	_half_round = half


## "idle", "walk" or (alice_diner) "run".
func play(loop: String) -> void:
	animation.play(loop)


## Puts the hips on `seat` (parent space) and bends the body. feet and hands: [left, right] in the space of this node,
## measured from the hips.
func sit(seat: Vector3, feet: Array[Vector3], hands: Array[Vector3], lean: float = SIT_LEAN) -> void:
	animation.stop()
	skeleton.reset_bone_poses()
	_head_ahead = null
	position = seat - Vector3(0.0, _hips_height, 0.0)
	var hips := Vector3(0.0, _hips_height, 0.0)
	_turn("hips", Vector3.RIGHT, -lean)
	for i in 2:
		var side: String = ["l", "r"][i]
		_reach("thigh_" + side, "shin_" + side, "foot_" + side, hips + feet[i], Vector3(0.0, 1.0, 0.6))
		_aim("foot_" + side, "toe_" + side, Vector3(0.0, -0.25, 1.0))
		_reach("upper_arm_" + side, "forearm_" + side, "hand_" + side, hips + hands[i], Vector3(0.5 if i == 0 else -0.5, -1.0, -0.3))
	_turn("neck", Vector3.RIGHT, lean * 0.8)


## Between the eyes, in the world.
func head_position() -> Vector3:
	return skeleton.to_global(_bone_at("head") + Vector3(0.0, 0.07, 0.0))


## Where a bone begins, in the world.
func joint(bone: String) -> Vector3:
	return skeleton.to_global(_bone_at(bone))


## Between the lips, in the world.
func mouth_position() -> Vector3:
	var index := skeleton.find_bone("head")
	var pose := skeleton.get_bone_global_pose(index)
	return skeleton.to_global(pose.origin + pose.basis * skeleton.get_bone_global_rest(index).basis.inverse() * MOUTH)


## Turns a bone around an axis of this node, degrees.
func _turn(bone: String, axis: Vector3, degrees: float) -> void:
	var index := skeleton.find_bone(bone)
	var pose := skeleton.get_bone_global_pose(index)
	pose.basis = Basis(axis, deg_to_rad(degrees)) * pose.basis
	skeleton.set_bone_global_pose(index, pose)


func turn_head(yaw: float, pitch: float = 0.0, roll: float = 0.0) -> void:
	_turn("head", Vector3.UP, yaw)
	_turn("head", Vector3.RIGHT, pitch)
	_turn("head", Vector3.BACK, roll)


## Turns the head to a point in the world, as far as a neck goes. For somebody who sits.
func look_toward(point: Vector3, seconds: float) -> void:
	var index := skeleton.find_bone("head")
	var from := skeleton.get_bone_pose_rotation(index)
	if _head_ahead == null:
		_head_ahead = from
	skeleton.set_bone_pose_rotation(index, _head_ahead)
	var way := to_local(point) - _bone_at("head")
	# the chest may be turned already: only what is missing, and no further than a neck goes
	var ahead := skeleton.get_bone_global_pose(index).basis * skeleton.get_bone_global_rest(index).basis.inverse() * Vector3.BACK
	var yaw := wrapf(atan2(way.x, way.z) - atan2(ahead.x, ahead.z), -PI, PI)
	var pitch := atan2(ahead.y, Vector2(ahead.x, ahead.z).length()) - atan2(way.y, Vector2(way.x, way.z).length())
	var across := Vector3.UP.cross(Vector3(ahead.x, 0.0, ahead.z)).normalized()
	_turn("head", across, clampf(rad_to_deg(pitch), -25.0, 25.0))
	_turn("head", Vector3.UP, clampf(rad_to_deg(yaw), -65.0, 65.0))
	var to := skeleton.get_bone_pose_rotation(index)
	if _head_turn != null:
		_head_turn.kill()
	if seconds <= 0.0:
		return
	skeleton.set_bone_pose_rotation(index, from)
	_head_turn = create_tween()
	_head_turn.tween_method(func(t: float) -> void: skeleton.set_bone_pose_rotation(index, from.slerp(to, t)), 0.0, 1.0, seconds).set_trans(Tween.TRANS_SINE)


## Closes a hand ("l" or "r") around something thin. All in the space of this node: point = the middle of the thing,
## along = where the back of the hand runs to, palm = where the palm looks. curl: fingers, degrees. elbow: see reach().
func grip(side: String, point: Vector3, along: Vector3, palm: Vector3, curl: float, elbow: Vector3 = ELBOW) -> void:
	along = along.normalized()
	palm = (palm - along * palm.dot(along)).normalized()
	reach(side, point - along * PALM.x - palm * PALM.y, elbow)
	var index := skeleton.find_bone("hand_" + side)
	var rest := skeleton.get_bone_global_rest(index)
	var was_along := (skeleton.get_bone_global_rest(skeleton.find_bone("fingers_" + side)).origin - rest.origin).normalized()
	var was_palm := was_along.cross(Vector3.BACK if side == "l" else Vector3.FORWARD).normalized()
	var turn := Basis(along, palm, along.cross(palm)) * Basis(was_along, was_palm, was_along.cross(was_palm)).inverse()
	skeleton.set_bone_global_pose(index, Transform3D(turn * rest.basis, _bone_at("hand_" + side)))
	_turn("fingers_" + side, along.cross(palm), curl)


## Wrist to a point, in the space of this node. elbow: where it points to, x away from the body.
func reach(side: String, point: Vector3, elbow: Vector3 = ELBOW) -> void:
	_reach("upper_arm_" + side, "forearm_" + side, "hand_" + side, point, Vector3(elbow.x if side == "l" else -elbow.x, elbow.y, elbow.z))


## Turns the upper body: spine aside (positive = to the right of the character), chest round and forward. Degrees.
func bend(aside: float, yaw: float, pitch: float) -> void:
	_turn("spine", Vector3.BACK, aside)
	_turn("chest", Vector3.UP, yaw)
	_turn("chest", Vector3.RIGHT, pitch)


## From the chair to standing at `to` (floor, parent space).
func stand_up(to: Vector3, seconds: float) -> void:
	var seated := capture()
	animation.play("idle")
	animation.seek(0.0, true)
	var standing := capture()
	animation.pause()
	var step := func(t: float) -> void:
		blend(smoothstep(0.1, 1.0, t), seated, standing)
		position = (seated[0] as Vector3).lerp(to, smoothstep(0.35, 1.0, t))
		position.y = lerpf((seated[0] as Vector3).y, to.y, smoothstep(0.1, 1.0, t))
	step.call(0.0)
	var rise := create_tween()
	rise.tween_method(step, 0.0, 1.0, seconds)
	Sfx.play_at(self, "chair")
	await rise.finished


## Walks from point to point (floor, parent space) and stands still at the end.
func walk_along(points: Array[Vector3], speed: float) -> void:
	play("walk")
	animation.speed_scale = speed / WALK_SPEED
	for target in points:
		var from := position
		var way := target - from
		if way.length() < 0.01:
			continue
		var turn := rotation.y
		var step := func(metres: float) -> void:
			position = from + way.normalized() * metres
			rotation.y = lerp_angle(turn, atan2(way.x, way.z), smoothstep(0.0, 0.5, metres))
		var walk := create_tween()
		walk.tween_method(step, 0.0, way.length(), way.length() / speed)
		await walk.finished
	animation.speed_scale = 1.0
	play("idle")


## Turns `bone` so that `child` lies in this direction.
func _aim(bone: String, child: String, direction: Vector3) -> void:
	var index := skeleton.find_bone(bone)
	var pose := skeleton.get_bone_global_pose(index)
	var now := (skeleton.get_bone_global_pose(skeleton.find_bone(child)).origin - pose.origin).normalized()
	pose.basis = Basis(Quaternion(now, direction.normalized())) * pose.basis
	skeleton.set_bone_global_pose(index, pose)


## Two bones and a target: the joint between them bends towards `hint`. Too far away = stretched out.
func _reach(upper: String, lower: String, end: String, target: Vector3, hint: Vector3) -> void:
	var a := _bone_at(upper)
	var upper_length := a.distance_to(_bone_at(lower))
	var lower_length := _bone_at(lower).distance_to(_bone_at(end))
	var way := target - a
	var distance := clampf(way.length(), absf(upper_length - lower_length) + 0.01, upper_length + lower_length - 0.005)
	way = way.normalized()
	var along := (upper_length * upper_length - lower_length * lower_length + distance * distance) / (2.0 * distance)
	var side := (hint - way * hint.dot(way)).normalized()
	var joint := a + way * along + side * sqrt(maxf(upper_length * upper_length - along * along, 0.0))
	_aim(upper, lower, joint - a)
	_aim(lower, end, a + way * distance - _bone_at(lower))


func _bone_at(bone: String) -> Vector3:
	return skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin


## The pose of the moment: node position first, then place and turn of every bone.
func capture() -> Array:
	var out: Array = [position]
	for i in skeleton.get_bone_count():
		out.append([skeleton.get_bone_pose_position(i), skeleton.get_bone_pose_rotation(i)])
	return out


## Everything but the node position, between two captured poses. t: 0 = a, 1 = b.
func blend(t: float, a: Array, b: Array) -> void:
	for i in skeleton.get_bone_count():
		skeleton.set_bone_pose_position(i, (a[i + 1][0] as Vector3).lerp(b[i + 1][0], t))
		skeleton.set_bone_pose_rotation(i, (a[i + 1][1] as Quaternion).slerp(b[i + 1][1], t))
