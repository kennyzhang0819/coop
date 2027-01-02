extends RefCounted
## What our side sees (r) and has seen (g) as a picture, a texel a cell. By stretches that are alike, as a loop over every cell of a
## large map takes milliseconds.

static var _runs: Array[PackedByteArray] = [] # nothing, only known, seen


static func image(world: RefCounted, reveal: bool) -> Image:
	return Image.create_from_data(world.size.x, world.size.y, false, Image.FORMAT_RG8, bytes(world.sees, world.knows, reveal))


## The same where all the land is known from the start.
static func home(world: RefCounted, reveal: bool) -> Image:
	var all := PackedByteArray()
	all.resize(world.sees.size())
	all.fill(255)
	return Image.create_from_data(world.size.x, world.size.y, false, Image.FORMAT_RG8, bytes(world.sees, all, reveal))


static func bytes(sees: PackedByteArray, knows: PackedByteArray, reveal := false) -> PackedByteArray:
	var n := sees.size()
	var out := PackedByteArray()
	if reveal:
		out.resize(n * 2)
		out.fill(255)
		return out
	if _runs.is_empty() or _runs[0].size() < n * 2:
		_runs = []
		for q: PackedByteArray in [PackedByteArray([0, 0]), PackedByteArray([0, 255]), PackedByteArray([255, 255])]:
			while q.size() < n * 2:
				q.append_array(q.duplicate())
			_runs.append(q)
	var i := 0
	var s_end := 0 # up to where sees stays as it is
	var k_end := 0
	while i < n:
		if i >= s_end:
			s_end = sees.find(0 if sees[i] else 255, i)
			if s_end < 0:
				s_end = n
		if i >= k_end:
			k_end = knows.find(0 if knows[i] else 255, i)
			if k_end < 0:
				k_end = n
		var end := mini(s_end, k_end)
		out.append_array(_runs[2 if sees[i] else (1 if knows[i] else 0)].slice(0, (end - i) * 2))
		i = end
	return out
