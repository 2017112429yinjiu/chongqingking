extends SceneTree

const Layout=preload("res://round_layout.gd")

func _initialize() -> void:
	call_deferred("audit")

func audit() -> void:
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	var layout=current_scene.layout
	var history: Dictionary={}
	var pass_all:=true
	var forms: Dictionary={}
	var seed_count:=512
	for n in seed_count:
		var items: Array[Dictionary]=layout.deal(n)
		var masks: Dictionary=layout.vacancy_masks(items)
		var density: Dictionary={}
		var mixed: Dictionary={}
		for id: String in masks:
			var pool: Dictionary=Layout.POOLS.data[id]
			var occupied:=0
			for index in pool.slots.size():
				if masks[id] & (1<<index): occupied+=1
			var gaps: int=pool.slots.size()-occupied
			if not density.has(pool.density): density[pool.density]=[]
			density[pool.density].append(gaps)
			if gaps>0 and occupied>0: mixed[pool.kind]=true
		for key: String in density:
			var values: Array=density[key]
			if not values.has(0) or (not values.has(2) and not values.has(3)):
				push_error("Missing full or sparse bay: %d %s"%[n,key])
				pass_all=false
			if not history.has(key): history[key]={}
			for i: int in values: history[key][i]=int(history[key].get(i,0))+1
		for kind: String in preload("res://disguise_catalog.gd").ITEMS:
			if not mixed.has(kind): pass_all=false
		forms=mixed
	seed(41627)
	layout.start_round(0)
	var changes: Array=[]
	for n in 48:
		var previous: Dictionary=layout.vacancy_masks(layout.placements)
		layout.next_round()
		var next: Dictionary=layout.vacancy_masks(layout.placements)
		var counts: Dictionary={}
		var altered_types: Dictionary={}
		for id: String in previous:
			var area: String=Layout.POOLS.data[id].density
			if not counts.has(area): counts[area]=[0,0]
			counts[area][1]+=1
			if previous[id]!=next[id]:
				counts[area][0]+=1
				altered_types[Layout.POOLS.data[id].kind]=true
		for kind: String in preload("res://disguise_catalog.gd").ITEMS:
			if not altered_types.has(kind): pass_all=false
		if not layout.new_vacancies(previous,next): pass_all=false
		changes.append(counts)
	var f:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	f.store_string(JSON.stringify({"seeds":seed_count,"vacancies_per_bay_histograms":history,"mixed_forms":forms.keys(),"consecutive_rounds":changes,"passed":pass_all},"  "))
	print("Layout sampler passed=",pass_all)
	quit(0 if pass_all else 1)
