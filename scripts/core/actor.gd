class_name Actor
extends Node3D
## A character model (assets/models/*.glb) that can play its loops, sit down and reach for things.
## The models look along +Z and share one skeleton (blender/scripts/characters.py). Every position given here is in the
## space of this node.

## Seated pose: how far the back leans back, degrees.
const SIT_LEAN := 8.0

var skeleton: Skeleton3D
var animation: AnimationPlayer

var _hips_height: float = 0.93


static func create(model: String) -> Actor:
	var actor := Actor.new()
	actor.name = model
	var body := (load("res://assets/models/%s.glb" % model) as PackedScene).instantiate()
	Ps1Material.apply_to_tree(body)
	actor.add_child(body)
	actor.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	actor.animation = body.find_children("*", "AnimationPlayer", true, false)[0]
	actor._hips_height = actor.skeleton.get_bone_global_rest(actor.skeleton.find_bone("hips")).origin.y
	return actor


## "idle" or "walk".
func play(loop: String) -> void:
	animation.play(loop)


## Puts the hips on `seat` (parent space) and bends the body. feet and hands: [left, right] in the space of this node,
## measured from the hips.
func sit(seat: Vector3, feet: Array[Vector3], hands: Array[Vector3], lean: float = SIT_LEAN) -> void:
	animation.stop()
	skeleton.reset_bone_poses()
	position = seat - Vector3(0.0, _hips_height, 0.0)
	var hips := Vector3(0.0, _hips_height, 0.0)
	_turn("hips", Vector3.RIGHT, -lean)
	for i in 2:
		var side: String = ["l", "r"][i]
		_reach("thigh_" + side, "shin_" + side, "foot_" + side, hips + feet[i], Vector3(0.0, 1.0, 0.6))
		_aim("foot_" + side, "toe_" + side, Vector3(0.0, -0.25, 1.0))
		_reach("upper_arm_" + side, "forearm_" + side, "hand_" + side, hips + hands[i], Vector3(0.5 if i == 0 else -0.5, -1.0, -0.3))
	_turn("neck", Vector3.RIGHT, lean * 0.8)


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


## Bends the fingers around something, degrees.
func close_hands(degrees: float) -> void:
	for side: String in ["l", "r"]:
		_turn("fingers_" + side, Vector3.RIGHT, degrees)


func turn_chest(yaw: float, pitch: float = 0.0) -> void:
	_turn("chest", Vector3.UP, yaw)
	_turn("chest", Vector3.RIGHT, pitch)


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
