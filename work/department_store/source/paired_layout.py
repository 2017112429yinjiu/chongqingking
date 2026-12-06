"""Two coordinated poses per article. The editable model is built in pose A."""


def new_pool():
    return {"members": [], "slots": [], "half_turn": False, "arrangements": [[], []]}


def register(pool, name, floor, first, second):
    pool["members"].append({"name": name, "home": [first[0], floor, first[1]]})
    for i, (x, z, yaw) in enumerate((first, second)):
        position = [x, floor, z]
        if position not in pool["slots"]:
            pool["slots"].append(position)
        pool["arrangements"][i].append([pool["slots"].index(position), (yaw-first[2]) % 360])
