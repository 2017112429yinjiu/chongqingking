extends RefCounted

const PALETTE: Array[Color]=[Color("#eee0be"),Color("#ae5540"),Color("#547562"),Color("#526b82"),Color("#b38e59"),Color("#353d39")]
const RESOLUTION:=256
const LIMIT:=48
const MAX_POINTS:=96
const BRUSHES: Array[int]=[2,5,10]
const DEFAULT_RADIUS:=3
const DEFAULT_FINISH:=Vector3(0,.49,0) # metalness, roughness, emission

# A mark addresses one mesh and its imported UVs. Unaddressed marks are
# whole-body patterns used by the earlier stamps and existing round records.
func stroke(ink: Image, orm: Image, glow: Image, mark: Array) -> void:
	var color: Color=mark[0]
	var finish: Vector3=mark[4] if mark.size()>4 else DEFAULT_FINISH
	var coverage:=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBA8)
	coverage.fill(Color.TRANSPARENT)
	var points: PackedVector2Array=mark[1]
	var radius: int=mark[2] if mark.size()>2 else DEFAULT_RADIUS
	var last:=points[0]*(RESOLUTION-1)
	for point in points:
		var at:=point*(RESOLUTION-1)
		var dx:=at.x-last.x
		if absf(dx)>RESOLUTION*.5: last.x+=signf(dx)*RESOLUTION
		var steps:=maxi(1,ceili(last.distance_to(at)/maxf(1,radius*.5)))
		for k in steps+1:
			var px:=Vector2i(last.lerp(at,float(k)/steps).round())
			for row in range(-radius,radius+1):
				var y:=px.y+row
				if y<0 or y>=RESOLUTION: continue
				var half:=floori(sqrt(radius*radius-row*row))
				var left:=posmod(px.x-half,RESOLUTION)
				var width:=2*half+1
				coverage.fill_rect(Rect2i(left,y,mini(width,RESOLUTION-left),1),Color.WHITE)
				if left+width>RESOLUTION: coverage.fill_rect(Rect2i(0,y,left+width-RESOLUTION,1),Color.WHITE)
		last=at

	# Composite once per texel per gesture, even where brush dabs overlap.
	var layer:=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBA8)
	var rect:=Rect2i(0,0,RESOLUTION,RESOLUTION)
	layer.fill(color)
	ink.blend_rect_mask(layer,coverage,rect,Vector2i.ZERO)
	layer.fill(Color(1,finish.y,finish.x,color.a))
	orm.blend_rect_mask(layer,coverage,rect,Vector2i.ZERO)
	layer.fill(Color(color.r*finish.z,color.g*finish.z,color.b*finish.z,color.a))
	glow.blend_rect_mask(layer,coverage,rect,Vector2i.ZERO)

var previous: Array=[]
var previous_color:=Color.TRANSPARENT
var previous_finish:=Vector3(-1,-1,-1)
var orm: Image
var glow: Image
var glow_texture: ImageTexture
var finish_texture: ImageTexture
var image: Image
var printed: ImageTexture

func apply(material: StandardMaterial3D, base: Color, finish: Vector3, marks: Array) -> void:
	var same_base:=previous_color==base and previous_finish==finish
	if same_base and previous==marks: return
	material.albedo_color=base if marks.is_empty() else Color.WHITE
	if marks.is_empty():
		image=null
		printed=null
		glow=null
		glow_texture=null
		orm=null
		finish_texture=null
	elif same_base and image!=null and marks.size()==previous.size()+1 and marks.slice(0,previous.size())==previous:
		stroke(image,orm,glow,marks.back())
	else:
		image=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBA8)
		image.fill(base)
		orm=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBA8)
		orm.fill(Color(1,finish.y,finish.x))
		glow=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBA8)
		glow.fill(Color(base.r*finish.z,base.g*finish.z,base.b*finish.z))
		for mark: Array in marks: stroke(image,orm,glow,mark)
	if image:
		printed=upload(image,printed)
		finish_texture=upload(orm,finish_texture)
		glow_texture=upload(glow,glow_texture)
	material.emission_enabled=finish.z>0 or marks.any(func(mark: Array): return mark.size()>4 and mark[4].z>0)
	material.emission=Color.BLACK if glow_texture else Color(base.r*finish.z,base.g*finish.z,base.b*finish.z)
	material.emission_texture=glow_texture
	material.albedo_texture=printed
	material.metallic_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_BLUE
	material.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	material.metallic_texture=finish_texture
	material.roughness_texture=finish_texture
	material.metallic=1.0 if finish_texture else finish.x
	material.roughness=1.0 if finish_texture else finish.y
	previous_finish=finish
	previous=marks.duplicate()
	previous_color=base

static func upload(image: Image, texture: ImageTexture) -> ImageTexture:
	var display: Image=image.duplicate()
	display.generate_mipmaps()
	if not texture: return ImageTexture.create_from_image(display)
	texture.update(display)
	return texture
