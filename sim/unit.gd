extends RefCounted
## A unit, a building or a resource.

var id := 0
var kind := ""
var d: Dictionary
var owner := 0
var team := 0
var pos := Vector2.ZERO
var was := Vector2.ZERO # a tick ago, for drawing between ticks
var face := 0.0
var r := 0.5
var aim := 0.0 # where its turret looked at aim_t; World.aim_of(u) says where it looks now
var aim_t := 0
var aim_to := INF # where that turns, or INF: forward again
var air := false
var structure := false
var hp := 1.0
var hp_max := 1.0
var shield := 0.0
var shield_max := 0.0
var extra := 0.0 # shield on top that never comes back
var energy := 0.0
var energy_max := 0.0
var speed := 0.0

var orders: Array = [] # dictionaries; the first is what it does
var path := PackedVector2Array()
var path_i := 0
var path_to := Vector2.INF
var laid := -1 # World.walls when the way was found
var short := false # the way ends before the goal, as near as one can come
var moving := false
var slot := -1 # its place in the packed arrays of the sim; resources and neutrals have none
var wake := 0 # tick it thinks again; anything new for it shows within four ticks
var last := 0 # tick it last thought
var coast := 0 # steps it still takes without thinking
var vel := Vector2.ZERO # the way it goes in a tick
var alarmed := true # a foe may be near, looked up every fourth tick
var dull := 0 # until when one before a barrier does not look for a target
var next_look := 0 # tick it looks for a better target
var shun := 0 # whom it could not get at
var shun_t := 0 # and until when it looks for others
var near_d := INF # how far off its target was at the last look
var penned := 0 # no way to its target: until then it only takes who is in reach
var mad := -999 # tick it turned on somebody who shot at it
var wet := true # buffs to be renewed
var looked := 0 # the picture of what we see that it was last put into
var spot := -1 # cell it last explored from
var stuck := 0
var hemmed_t := 0 # the same over six seconds: when, and how far it had to go then
var hemmed_d := 0.0
var thin := 0 # tick until which nobody pushes it: friends had walled it in
var stuck_t := 0
var stuck_to := Vector2.INF # where it went then
var stuck_d := 0.0 # how far it had to go then
var stuck_at := Vector2.ZERO
var home := Vector2.ZERO # where it stands when idle

var tgt := 0
var ring := 0.0 # on which side of the target it found a place, and until when that holds
var ring_t := 0
var ring_of := 0
var cds := PackedFloat32Array() # seconds until each weapon is ready
var ab_cd := {} # ability -> tick it is ready again
var buffs := {} # name -> {until, v}
var channel := {} # what it is casting: {a, end, p, u}
var hit_tick := -999 # when it last lost health
var sore := -999 # when by its own side
var fire_tick := -999
var cast_tick := -999
var born := 0
var dies := 0 # tick its time is up, or 0
var heat := 0 # shots in a row
var kills := 0
var level := 0 # stripes of the Marshal's people
var worth := 0.0 # the army's worth it has killed
var spur := 1.0 # attacks so much faster near the Standard or the Alpha
var spur_walk := 1.0 # and walks
var returned := false # came back once already

# what its kind says, copied by _wear
var armed := false
var flies := false # goes over rock
var girth := 0 # which ways are wide enough, see ways.gd
var half := Vector2.ZERO # of a building, to its edges
var keep := 0.4 # how near its middle comes to rock
var stays := false
var lively := false # something of its own goes on each tick
var aims := 0 # whom its weapons hit: 1 ground, 2 air, 4 a building
var pen := 0.0 # how much nearer others count as targets: whole classes, see docs/sim.md
var varies := false # and it depends on what it does
var mends := false # heals
var turret := 0.0 # how fast its turret turns, radians a second; 0: it has none
var planted := false # set up where it stands
var gazed := 0.0 # takes so much more damage, as a part, until the tick `gazed_t`: the Regard looks at it
var gazed_t := 0
var strafes := false # shoots on the move
var sight := 9.0
var hurts := 7 # whom it is a danger to, as aims
var odd := false # never a target
var tall := false
var ghost := false
var w_house := -1
var bomb := false
var keeps := false # goes on shooting further than it begins
var picky := false # its weapon does not reach whom is near
var railed := false
var holds := false # told to, and does
var champion := false # a hero: passes friends, and pushes small foes aside
var breach := 0.0 # a wall or gate the enemy breaks: how long a way round it is worth, in cells for each of its own
var bar := 0 # the first barrier its way leads through
var sap_n := 0 # how often it has waited in vain
var sap_d := INF # how far off it was the last time
var sap_to := Vector2.INF # where it was going then
var sap_laid := 0 # and how the walls stood
var sap := 0 # the barrier on its way that it is at
var sap_t := 0 # until when it waits behind the others who are at it
var heavy := false # does not give way
var helps := false # heals or charges others, or locks on by itself
var each_tick := false # a building, or helps
var w_ground := -1 # which weapon for whom
var w_air := -1

# renewed with the buffs
var pace := 0.0 # cells a second
var reach := PackedFloat32Array() # of each weapon
var w_far := 0.0 # the longest of them

# what buffs come to, renewed each tick
var stunned := false
var rooted := false
var disarmed := false
var cloaked := false
var seen := true # by the other side, when cloaked
var m_speed := 1.0
var m_attack := 1.0
var m_armor := 0.0
var lifted := false

var up := 0.0 # how high above the ground it stands, on a wall: sim/fort.gd
var fleeing := false # falls back to the next ring, for who draws it
var open := false # a gate with one of its own side in it, for who draws it

var built := 1.0 # share of a building that is done
var queue: Array = []
var rally := Vector2.INF
var rally_u := 0
var larvae := 0
var larva_t := 0.0
var warp_t := 0.0
var pump_t := 0.0
var digging := false # a drill or pump that brings something, for who draws it
var patch := 0 # the ore a drill stands on
var left := 0 # ore or oil in a patch, vent or pump
var in_step := 0.0 # the most it walks at, to stay with the others; 0: as fast as it can. Whoever changes it sets `wet`
var cargo: Array = []
var inside := 0
var zone := Vector2.INF # circle a bomber is set on
var mirage := false
var camp := false # guards a place, see camps.gd
var tame := false # and minds nobody, nor does anybody mind it unless told to
var stray := false # a fight led it off its place
var tag := "" # what a mission calls it
var trait_ := "" # of an elite, sim/missions/elites.gd
var barrier_t := 0
var guard_t := 0
var auto := {} # what it was told to do by itself, or not
var healer := 0 # who mends it, one at a time
var healed := -99


func attr(a: String) -> bool:
	return a in d.attrs


func dead() -> bool:
	return hp <= 0.0


func buff(name: String) -> bool:
	return buffs.has(name)
