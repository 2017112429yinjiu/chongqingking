extends Node3D

const MODEL=preload("res://shop_staff.glb")
const MINI_SCALE:=.2
const IVORY:=Color("#ede9dc")
var weapon: Node3D
var skin:=StandardMaterial3D.new()
var limbs: Array[MeshInstance3D]=[]
var swing:=0.0
var phase:=0.0
var previous:=Vector3.ZERO
var model: Node3D
var pose:=0
var kick:=0.0
var aim_pitch:=0.0
var reload_fraction:=0.0
var joints: Dictionary={}
var aim_rig: Node3D
var upper_body: Array[Node3D]=[]
var breath:=0.0
var gait_direction:=Vector2(0,-1)

static func rounded(parent: Node3D,colour: Color) -> MeshInstance3D:
	var part:=MeshInstance3D.new()
	var geo:=CapsuleMesh.new()
	geo.radius=.32
	geo.height=1
	geo.radial_segments=16
	geo.rings=5
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=colour
	mat.roughness=.70
	geo.material=mat
	part.mesh=geo
	parent.add_child(part)
	return part

static func span(part: Node3D,a: Vector3,b: Vector3,width: float,depth: float) -> void:
	var direction:=(b-a).normalized()
	var x_axis:=direction.cross(Vector3.FORWARD)
	if x_axis.length_squared()<.001: x_axis=direction.cross(Vector3.RIGHT)
	x_axis=x_axis.normalized()
	part.transform=Transform3D(Basis(x_axis*(width/.64),direction*(a.distance_to(b)+width*.66),x_axis.cross(direction)*(depth/.64)),(a+b)*.5)

static func grip(parent: Node3D,point: Vector3,angle: float) -> MeshInstance3D:
	var hand:=rounded(parent,Color("#d3ad82"))
	hand.position=point
	hand.rotation.z=angle
	hand.scale=Vector3(.137,.085,.16)
	return hand


func build(mini: bool) -> void:
	model=MODEL.instantiate()
	add_child(model)
	scale=Vector3.ONE*(MINI_SCALE if mini else 1.0)
	skin.roughness=.49
	skin.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for part: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		var uniform:=str(part.name).begins_with("Inspector") or str(part.name).begins_with("Shoe")
		part.visible=not mini or not uniform
		if not uniform and mini: part.material_override=skin
		if str(part.name).begins_with("Arm") or str(part.name).begins_with("Leg") or str(part.name).begins_with("Shoe"):
			limbs.append(part)
		if not mini and part in limbs: part.hide()
		elif not mini: upper_body.append(part)
	if not mini:
		aim_rig=Node3D.new()
		model.add_child(aim_rig)
		weapon=preload("res://scattergun.glb").instantiate()
		aim_rig.add_child(weapon)
		for side in [-1,1]:
			var segments: Array=[]
			for color in ["#34534b","#b39372","#31453e","#303c37","#483c32"]:
				segments.append(rounded(model,Color(color)))
			segments.append(grip(model,Vector3.ZERO,0))
			joints[side]=segments
	previous=global_position


func _process(delta: float) -> void:
	var dx:=global_position-previous
	previous=global_position
	var distance:=Vector2(dx.x,dx.z).length()
	var walking:=distance>.0003 and distance<.7
	var speed:=distance/maxf(delta,.001) if walking else 0.0
	swing=lerpf(swing,clampf(speed/4.5,0,1.3),1-exp(-delta*10))
	if walking:
		phase=fmod(phase+distance*5.0,TAU)
		var local:=global_basis.orthonormalized().inverse()*dx
		gait_direction=Vector2(local.x,local.z).normalized()
	if weapon:
		tick_hunter(delta)
		return
	model.position=Vector3(0,.095,.022) if pose==1 else (Vector3(0,.238,.86) if pose==2 else Vector3.ZERO)
	model.rotation.x=-PI/2 if pose==2 else (-.26 if pose==1 else 0.0)
	model.scale=Vector3(1,.57,1) if pose==1 else Vector3.ONE
	for part in limbs:
		var sign_x:=1 if str(part.name).ends_with("Left") else -1
		var arm:=str(part.name).begins_with("Arm")
		part.rotation.x=sin(phase)*swing*.37*(-sign_x if arm else sign_x)
		if pose==1: part.rotation.x+=.65 if arm else -.28
		elif pose==2 and arm: part.rotation.x+=.86

func tick_hunter(delta: float) -> void:
	kick=move_toward(kick,0,delta*6.5)
	var bob:=absf(sin(phase))*.028*swing
	breath=fmod(breath+delta*2.1,TAU)
	var dip:=sin(PI*reload_fraction)
	var spine:=Basis.from_euler(Vector3(-.045+aim_pitch*.075+kick*.065,-.065+sin(phase)*swing*.044,-.018+sin(phase)*swing*.030-dip*.072))
	var waist:=Vector3(0,.70,0)
	var torso:=Transform3D(spine,waist-spine*waist+Vector3.UP*sin(breath)*.005)
	for piece in upper_body: piece.transform=torso
	model.position.y=-bob
	aim_rig.position=torso*Vector3(.116,1.16+.018*sin(phase)*swing,-.27+.055*kick)
	aim_rig.rotation=Vector3(clampf(aim_pitch,-1.1,1.1)+kick*.12-dip*.42,-.09,dip*.48-.055)
	for side: int in joints:
		var seg: Array=joints[side]
		var shoulder:=torso*Vector3(side*.17,1.11,0)
		var hand:=aim_rig.transform*(Vector3(.016,-.050,.095) if side>0 else Vector3(-.032,-.033,-.16))
		if not weapon.visible:
			hand=Vector3(side*.16,1.12,-.22-(kick*.28 if side>0 else 0.0))
		var reach:=hand-shoulder
		var pole:=Vector3(side*.55,-1,.32)
		var bend:=(pole-pole.project(reach)).normalized()
		var elbow:=(shoulder+hand)*.5+bend*sqrt(maxf(.002,.265*.265-reach.length_squared()*.25))
		span(seg[0],shoulder,elbow,.135,.13)
		span(seg[1],elbow,hand,.09,.085)
		seg[5].position=hand
		var cycle:=phase+(PI if side<0 else 0.0)
		var stride:=cos(cycle)*.27*swing
		var lift:=maxf(0,sin(cycle))*.12*swing
		var foot:=Vector3(side*.115+stride*gait_direction.x,.069+lift+bob,side*.083+stride*gait_direction.y)
		var hip:=Vector3(side*.085,.695,.025)
		var leg:=foot-hip
		var forward:=Vector3.FORWARD
		var knee:=(hip+foot)*.5+(forward-forward.project(leg)).normalized()*sqrt(maxf(.003,.335*.335-leg.length_squared()*.25))
		span(seg[2],hip,knee,.146,.158)
		span(seg[3],knee,foot,.114,.128)
		seg[4].position=foot+Vector3.FORWARD*.036
		seg[4].scale=Vector3(.22,.13,.36)


func paint(colour: Color, strokes: Array) -> void:
	skin.albedo_color=colour if strokes.is_empty() else Color.WHITE
	if strokes.is_empty():
		skin.albedo_texture=null
		return
	var im:=Image.create(256,256,false,Image.FORMAT_RGB8)
	im.fill(colour)
	for stroke: Array in strokes:
		var points: PackedVector2Array=stroke[1]
		var last:=points[0]*255
		for point in points:
			var at:=point*255
			var steps:=maxi(1,ceili(last.distance_to(at)))
			for k in steps+1:
				var px:=Vector2i(last.lerp(at,float(k)/steps).round())
				for row in range(-3,4):
					var half:=floori(sqrt(9-row*row))
					for column in range(-half,half+1):
						im.set_pixel(posmod(px.x+column,256),clampi(px.y+row,0,255),stroke[0])
			last=at
	im.generate_mipmaps()
	skin.albedo_texture=ImageTexture.create_from_image(im)
