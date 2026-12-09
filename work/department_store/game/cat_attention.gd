extends SkeletonModifier3D

# Apply the player's attention after the baked gait, around anatomical axes.
# The imported rig faces +Z. Its wrapper turns it toward gameplay forward.
const JOINTS := [&"Neck",&"Head",&"Eye_L",&"Eye_R",&"Ear_L",&"Ear_R",&"tail2",&"tail4"]
var joints:=PackedInt32Array()
var local_axes: Array[Quaternion]=[]
var gaze:=Vector2.ZERO
var head:=Vector2.ZERO
var target:=Vector2.ZERO
var bank:=0.0
var tail_drag:=0.0
var effort:=0.0
var time:=0.0

func _ready() -> void:
	var rig:=get_skeleton()
	for joint in JOINTS:
		var index:=rig.find_bone(joint)
		joints.append(index)
		local_axes.append(rig.get_bone_global_rest(index).basis.get_rotation_quaternion())

func rotate_joint(rig: Skeleton3D, index: int, pitch: float, yaw: float, roll:=0.0) -> void:
	var axes:=local_axes[index]
	var delta_rot:=Quaternion(Vector3.UP,yaw)*Quaternion(Vector3.RIGHT,-pitch)*Quaternion(Vector3.BACK,roll)
	var bone:=joints[index]
	rig.set_bone_pose_rotation(bone,(rig.get_bone_pose_rotation(bone)*axes.inverse()*delta_rot*axes).normalized())

func _process_modification_with_delta(delta: float) -> void:
	if joints.is_empty(): return
	var rig:=get_skeleton()
	# Eyes arrive at a new fixation first. The head follows a moment later.
	var quiet:=1.0-effort
	var glance:=Vector2(.11*sin(time*1.65)+.065*sin(time*2.87+.35),.045*sin(time*1.2))
	var interest:=target + quiet*glance
	head=head.lerp(interest*(.44-.23*effort),1-exp(-delta*5.4))
	var residual:=interest-head
	var eye_goal:=Vector2(clampf(residual.x*.62,-.19,.19),clampf(residual.y*.64,-.125,.125))
	gaze=gaze.lerp(eye_goal,1-exp(-delta*19))
	tail_drag=lerpf(tail_drag,bank,1-exp(-delta*4))
	rotate_joint(rig,0,head.y*.48,head.x*.42,bank*.22)
	rotate_joint(rig,1,head.y*.52,head.x*.58,-bank*.15)
	for i in [2,3]: rotate_joint(rig,i,gaze.y,gaze.x)
	for i in [4,5]:
		var side: float=-1.0 if i==4 else 1.0
		var beat:=fposmod(time+(2.32 if i==4 else 0.0),5.83)
		var flick: float=sin(PI*beat/.38) if beat<.38 else 0.0
		rotate_joint(rig,i,-.09*effort-.07*flick,head.x*.27+side*flick*.19,side*.13*flick)
	rotate_joint(rig,6,0,-bank*.66,0)
	rotate_joint(rig,7,0,-tail_drag*.74,0)
