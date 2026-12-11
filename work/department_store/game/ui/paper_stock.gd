extends StyleBox
## A single sheet of shop stationery. Margins remain part of container layout.
var stock_color := Color("#f3e7c9")
var ribbon := false

func _draw(item: RID, rect: Rect2) -> void:
	var edge := PackedVector2Array()
	var w := rect.size.x
	var h := rect.size.y
	var origin := rect.position
	if w < 28 or h < 14: return
	edge.append(origin + Vector2(0, 0))
	edge.append(origin + Vector2(w, 0))
	if ribbon:
		edge.append(origin + Vector2(w - 14, h))
	else:
		edge.append(origin + Vector2(w, h - 4))
		var teeth := maxi(1, roundi(w / 14))
		for i in range(teeth - 1, -1, -1):
			edge.append(origin + Vector2(w * (i + 0.5) / teeth, h))
			edge.append(origin + Vector2(w * i / teeth, h - 4))
	if ribbon: edge.append(origin + Vector2(0, h))
	RenderingServer.canvas_item_add_polygon(item, edge, PackedColorArray([stock_color]))
