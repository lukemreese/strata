"""Strata's songs. The main theme (THEME) is in D minor on the title screen. Each age has its own
version of it, or a piece built from its first five notes (1 5 4 3 2), so the tune descends with the
animals and comes home in a major key on today's prairie."""

from .score import Song

# --- the main theme: 8 bars, and a second half
THEME = "1:1.5 5:.5 4 3 | 2:2.5 3:.5 1 | 1:1.5 5:.5 6 5 | 4:3 r | 6:1.5 5:.5 4 3 | 5:2 3 2 | 1:1.5 2:.5 4 2 | 1:3 r"
THEME_CH = "1 7 6 4 6 3 4/5 1"
TURN = "6:1.5 7:.5 1':2 | 7:1.5 1':.5 2':2 | 3':1.5 2':.5 1' 7 | 5:3 r | 6:1.5 7:.5 1':2 | 2':1.5 1':.5 7:2 | 5:1.5 4:.5 3 1 | 2:3 r"
TURN_CH = "6 7 1 1 6 7 3 5"
# the same tune in three
WALTZ = "1:2 5 | 4:2 3 | 2:3 | 3:2 1 | 1:2 5 | 6:2 5 | 4:3 | 4 3 2 | 6:2 5 | 4:2 3 | 5:3 | 3:2 2 | 1:2 2 | 4:2 2 | 1:3 | 1:2 r"
WALTZ_CH = "1 6 7 1 1 4 4 5 6 4 3 1 4 5 1 1"

PULSE = "1 2 3 4 3 2 4 3"
ROLL = "1 2 3 4 5 4 3 2"
SOFT = {"kick": "x.....o.x....o..", "shaker": "..o...o...o...o."}
WALK = {"kick": "x.......x.......", "shaker": "o.o.o.o.o.o.o.o.", "clave": "....o.......o..."}
HUNT = {"tom": "x..x..x.x..x..x.", "frame": "..o.o..o..o.o.oo", "kick": "x.......x......."}
CHASE = {"kick": "x...x...x...x...", "frame": "....x.......x..o", "shaker": "xoxoxoxoxoxoxoxo", "tom": "......o...o....."}
CHASE_FILL = {"tom": "x.x.x.xxx.x.xxxx", "tomhi": ".x.x.x...x.x...."}

SONGS = [
    # ------------------------------------------------------------ screens
    Song("title", "Strata", 100, "D", "aeolian", [
        dict(chords="1 6 3 7", arp=PULSE, bass="1:4", pad="pad"),
        dict(chords=THEME_CH, melody=THEME, arp=PULSE, bass="1:1.5 1:.5 5:1 1:1", drums=SOFT),
        dict(chords=TURN_CH, melody=TURN, lead="strings", counter="1:4 | 2:4 | 3:4 | 3:4 | 1:4 | 2:4 | 7,:4 | 7,:4",
             second="horn", arp=ROLL, bass="1:1.5 1:.5 5:1 1:1", drums=WALK, lead_vel=112),
        dict(chords=THEME_CH, melody=THEME, lead="horn", arp=ROLL, bass="1:1 8:.5 1:.5 5:1 1:1", drums=CHASE, fill=CHASE_FILL),
    ], loop=4, volume=88),
    Song("credits", "Up the Column", 88, "D", "aeolian", [
        dict(chords="1 1 6 6", arp=PULSE, arp_on="bell", bass="1:4"),
        dict(chords=THEME_CH, melody=THEME, arp=PULSE, bass="1:3 5:1"),
        dict(chords=TURN_CH, melody=TURN, lead="strings", arp=PULSE, bass="1:2 5:2", drums=SOFT),
        dict(chords=THEME_CH, melody=THEME, lead="horn", counter="5:2 5:2 | 4:4 | 3:4 | 1:4 | 4:4 | 5:4 | 6:2 7:2 | 5:4",
             second="flute", arp=ROLL, bass="1:1.5 1:.5 5:1 1:1", drums=WALK),
        dict(chords="6 7 1 1 6 7 3 3", melody="1':4 | 2':4 | 3':2 1':2 | 5:4 | 1':4 | 2':2 4':2 | 5':4 | 5':3 r", lead="flute",
             counter="6:2 1':2 | 7:2 5:2 | 5:4 | 3:4 | 6:2 1':2 | 7:4 | 7:4 | 7:4", arp=ROLL, bass="1:1.5 1:.5 5:1 1:1", drums=WALK),
        dict(chords=THEME_CH, melody=THEME, lead="strings", arp=ROLL, bass="1:1 8:.5 1:.5 5:1 1:1", drums=CHASE, fill=CHASE_FILL,
             lead_vel=114),
        dict(chords="4 1 4 1", melody="4:3 3 | 1:4 | 4:2 5 6 | 5:4", arp=PULSE, bass="1:4"),
    ], loop=4, volume=88),
    Song("the_end", "The End", 72, "D", "ionian", [
        dict(chords="1 5 6 4 1/5 1 1", melody="1:1.5 5:.5 4 3 | 2:3 r | 3:1.5 2:.5 1:2 | 1:4 | 3:2 2:2 | 1:4 | 1:4",
             arp=PULSE, arp_on="bell", bass="1:4"),
    ], loop=None, volume=84),

    # ------------------------------------------------------------ the present
    Song("camp", "Field Camp", 84, "G", "ionian", [
        dict(chords="1 4 1 5 6 4 5 1", melody="3 5:.5 5:.5 6 5 | 4:1.5 3:.5 1:2 | 3 5:.5 5:.5 1' 7 | 5:3 r | 6 1' 6 5 | 4 6 4:2 | 2:1.5 3:.5 4 2 | 1:3 r",
             lead="pluck", arp="1 r 2 3 r 2 3 2", arp_on="pluck", arp_vel=52, bass="1:2 5:2", pad="pad", pad_vel=44),
        dict(chords="4 1 4 5 6 3 4/5 1", melody="1':2 6:2 | 5:3 3 | 4 5 6 1' | 2':3 r | 1':2 6:2 | 5 7 5:2 | 6 4 5 7 | 1':3 r",
             lead="flute", arp="1 r 2 3 r 2 3 2", arp_vel=60, bass="1:2 5:2", pad_vel=48, drums={"shaker": "..o...o...o...o."}),
    ], volume=74),
    Song("town", "Jordan, Montana", 108, "C", "ionian", [
        dict(chords="1 1 4 1 5 4 1 5", melody="5:.5 6:.5 5 3 1 | 3:2 r:2 | 6:.5 1':.5 6 4 6 | 5:3 r | 2 4 5 7 | 6 5 4 6 | 5:.5 6:.5 5 3 1 | 2:3 r",
             lead="pluck", bass="1 5 1 5", arp="r 2 r 3 r 2 r 3", arp_on="kalimba", arp_vel=60, pad=None,
             drums={"kick": "x...o...x...o...", "clave": "..o...o...o...o.", "shaker": "o.o.o.o.o.o.o.o."}),
        dict(chords="4 1 4 1 6 2 5 5", melody="1':1.5 6:.5 4 6 | 5:2 3:2 | 1':1.5 6:.5 4 6 | 5:3 r | 6 1' 3':2 | 2':1.5 1':.5 6 4 | 5 7 2' 7 | 5:3 r",
             lead="flute", counter="6:4 | 5:4 | 6:4 | 5:4 | 1':4 | 4:4 | 7:4 | 5:4", bass="1 5 1 5", arp="r 2 r 3 r 2 r 3", pad=None,
             drums={"kick": "x...o...x...o...", "clave": "..o...o...o...o.", "shaker": "o.o.o.o.o.o.o.o."}),
    ], volume=72),
    Song("museum", "Hall of Lost Lineages", 76, "F", "lydian", [
        dict(chords="1 2 1 2 6 3 2 1", melody="5:2 3 1 | 2:3 r | 5:2 3' 1' | 2':3 r | 1':2 6 3 | 5:2 7:2 | 6:2 4:2 | 5:3 r",
             lead="bell", arp="1 2 3 2 1 2 3 2", arp_on="kalimba", arp_vel=56, bass="1:4", pad="strings", pad_vel=40),
        dict(chords="6 2 3 6 6 2 5 1", melody="1:1.5 3:.5 6:2 | 4:3 r | 5:1.5 7:.5 2':2 | 1':3 r | 3':2 1' 6 | 4 6 2':2 | 2':2 7 5 | 1':3 r",
             lead="flute", arp="1 2 3 2 1 2 3 2", arp_on="kalimba", arp_vel=56, bass="1:4", pad="strings", pad_vel=44),
    ], volume=70),
    Song("prairie", "Prairie, Today", 88, "D", "ionian", [
        dict(chords="1 4 1 5", arp=PULSE, bass="1:4"),
        dict(chords="1 5 6 4 6 1 2/5 1", melody=THEME.replace("6:1.5 5:.5 4 3", "6:1.5 5:.5 3 1"), arp=PULSE, bass="1:2 5:2"),
        dict(chords="4 5 1 1 4 5 6 5", melody=TURN.replace("5:1.5 4:.5 3 1", "6:1.5 5:.5 3 1"), lead="strings",
             counter="4:4 | 5:4 | 5:4 | 3:4 | 4:4 | 5:4 | 1:4 | 7,:4", second="horn", arp=ROLL, bass="1:2 5:2", drums=SOFT),
        dict(chords="1 5 6 4 6 1 2/5 1", melody=THEME.replace("6:1.5 5:.5 4 3", "6:1.5 5:.5 3 1"), lead="horn", arp=ROLL,
             bass="1:1.5 1:.5 5:1 1:1", drums=WALK),
    ], loop=4, volume=80),

    # ------------------------------------------------------------ the ages
    Song("hell_creek", "Hell Creek", 84, "D", "dorian", [
        dict(chords="1 1 4 1", bass="1:1.5 1:2.5", arp="1 r 3 r 4 3 r 2", arp_on="kalimba", drums={"tom": "x..o....x..o..o.", "shaker": "o.o.o.o.o.o.o.o."}),
        dict(chords="1 4 1 7 1 4 7 1", melody="1:1.5 5:.5 4 3 | 4:2 6:2 | 5:1.5 4:.5 3 1 | 2:3 r | 1:1.5 5:.5 1' 7 | 6:2 4:2 | 2:1.5 3:.5 4 2 | 1:3 r",
             bass="1:1.5 1:2.5", arp="1 r 3 r 4 3 r 2", arp_on="kalimba", drums={"tom": "x..o....x..o..o.", "shaker": "o.o.o.o.o.o.o.o."}),
        dict(chords="6 7 1 1 6 7 4 5", melody="3':2 1' 6 | 2':3 r | 1':1.5 7:.5 5 3 | 5:3 r | 6 1' 3':2 | 2':2 4' 2' | 1':1.5 6:.5 4 6 | 5:3 r",
             lead="horn", counter="1':4 | 7:4 | 5:4 | 3:4 | 1':4 | 7:4 | 6:4 | 7:4", bass="1:1.5 1:1.5 5:1", arp=PULSE, arp_on="pluck", arp_vel=60, drums=HUNT),
    ], loop=4, volume=80),
    Song("impact_winter", "The Dark Year", 54, "D", "phrygian", [
        dict(chords="1 1 2 1", bass="1:4", pad="strings", pad_vel=50, drums={"swell": "o..............."}),
        dict(chords="1 2 1 7 4 2 7 1", melody="1:3 r | r:4 | 5:2 4 3 | 2:3 r | 1':2 6 4 | 2:3 r | 2:1.5 3:.5 4 2 | 1:3 r",
             lead="bell", bass="1:4", pad="strings", pad_vel=50, drums={"kick": "o..............."}),
        dict(chords="6 2 4 1 6 2 7 1", melody="1:4 | 2:4 | 4:3 6 | 5:3 r | 1':4 | 6:2 4:2 | 4:2 2:2 | 1:3 r", lead="flute", lead_vel=78,
             bass="1:4", pad="strings", pad_vel=54, drums={"kick": "o.......o......."}),
    ], loop=4, volume=76, reverb=70),
    Song("corral_bluffs", "What Came Back", 96, "G", "ionian", [
        dict(chords="1 4 6 5", arp=ROLL, arp_on="kalimba", bass="1:4", pad=None),
        dict(chords="1 5 6 4 4 1 2 5", melody="1:1.5 5:.5 4 3 | 2:2 5:2 | 3:1.5 2:.5 1:2 | 4:3 r | 6:1.5 5:.5 4 6 | 5:2 3:2 | 4:1.5 3:.5 2 4 | 5:3 r",
             arp=ROLL, arp_on="kalimba", bass="1:2 5:2", drums={"shaker": "o...o...o...o..."}),
        dict(chords="6 3 4 1 6 3 2/5 1", melody="1':1.5 7:.5 6:2 | 7:2 5:2 | 6 4 1' 6 | 5:3 r | 3':1.5 2':.5 1':2 | 7:2 5:2 | 4 6 5 7 | 1':3 r",
             lead="flute", counter="3:4 | 3:4 | 1:4 | 3:4 | 6:4 | 5:4 | 4:2 5:2 | 5:4", arp=ROLL, arp_on="kalimba", bass="1:2 5:2", drums=SOFT),
    ], loop=4, volume=78),
    Song("bighorn", "Hothouse", 104, "A", "mixolydian", [
        dict(chords="1 1 7 1", arp="1 3 r 4 r 3 2 r", arp_on="kalimba", bass="1:1.5 1:1 5:.5 1:1",
             drums={"kick": "x..x....x..x....", "clave": "x..x..x...x.x...", "shaker": "oooooooooooooooo"}),
        dict(chords="1 7 4 1 1 7 4 5", melody="1:.5 5:1 4:.5 3:2 | 2:.5 4:1 2:.5 7,:2 | 1:.5 4:1 6:.5 4:2 | 5:3 r | 1':.5 5:1 6:.5 5:2 | 4:.5 2:1 4:.5 7:2 | 6:.5 4:1 6:.5 1':2 | 7:3 r",
             lead="pluck", arp="1 3 r 4 r 3 2 r", arp_on="kalimba", bass="1:1.5 1:1 5:.5 1:1",
             drums={"kick": "x..x....x..x....", "clave": "x..x..x...x.x...", "shaker": "oooooooooooooooo"}),
        dict(chords="4 1 7 1 4 1 7 1", melody="1':2 6:2 | 5:3 r | 2':2 7:2 | 1':3 r | 4':1.5 3':.5 1' 6 | 5:2 3:2 | 4 2 7, 2 | 1:3 r", lead="flute",
             arp="1 3 r 4 r 3 2 r", arp_on="pluck", bass="1:1.5 1:1 5:.5 1:1",
             drums={"tom": "x..x....x..x..o.", "clave": "x..x..x...x.x...", "shaker": "oooooooooooooooo"}),
    ], loop=4, volume=76),
    Song("green_river", "Fossil Lake", 100, "F", "lydian", [
        dict(chords="1 2 1 2", arp="1 2 3 4 3 2", bass="1:3", pad="pad"),
        dict(chords="1 2 5 1 1 2 2 5 6 2 3 1 2 5 1 1", melody=WALTZ, arp="1 2 3 4 3 2", bass="1:3"),
        dict(chords="6 6 2 2 5 5 1 1 6 6 2 2 3 5 1 1", melody="1':2 7 | 6:3 | 4:2 6 | 2':3 | 7:2 5 | 2':3 | 1':2 5 | 3:3 | 3':2 1' | 6:3 | 6:2 2' | 4':3 | 3':2 7 | 5:2 7 | 1':3 | 1':2 r",
             lead="strings", counter="3:3 | 3:3 | 2:3 | 6:3 | 5:3 | 7:3 | 5:3 | 1:3 | 6:3 | 3:3 | 4:3 | 6:3 | 7:3 | 2:3 | 3:3 | 5:3", second="flute",
             arp="1 2 3 4 3 2", bass="1:2 5:1", drums={"shaker": "..o.oo"}),
    ], beats=3, loop=4, volume=76),
    Song("white_river", "Badlands", 80, "E", "dorian", [
        dict(chords="1 1 7 7", bass="1:4", arp="1 r r 3 r r 4 r", arp_on="pluck"),
        dict(chords="1 7 4 1 3 7 4 1", melody="5:3 4:.5 3:.5 | 4:2 2:2 | 1:1.5 4:.5 6 4 | 5:3 r | 7:2 5:2 | 4:1.5 5:.5 4 2 | 1:1.5 2:.5 4 6 | 5:3 r",
             lead="strings", bass="1:3 5:1", arp="1 r r 3 r r 4 r", arp_on="pluck", drums={"frame": "o.......o..o...."}),
        dict(chords=THEME_CH.replace("6", "4"), melody="1:1.5 5:.5 4 3 | 2:2 4:2 | 1:1.5 4:.5 6 4 | 4:3 r | 6:1.5 5:.5 4 1 | 5:2 3:2 | 1:1.5 4:.5 5 2 | 1:3 r",
             lead="flute", counter="5:4 | 4:4 | 4:4 | 1:4 | 4:4 | 7:4 | 6:2 7:2 | 5:4", second="horn", bass="1:2 5:2", arp=PULSE, arp_vel=62,
             drums={"frame": "x.....o.x..o....", "shaker": "..o...o...o...o."}),
    ], loop=4, volume=78),
    Song("ashfall", "Before the Ash", 112, "D", "mixolydian", [
        dict(chords="1 7 4 1", bass="1:1 1:.5 5:.5 1:1 5:1", arp="1 2 3 2 4 2 3 2", arp_on="pluck", drums={"frame": "x..xo.x.x..xo.x.", "shaker": "xoxoxoxoxoxoxoxo"}),
        dict(chords="1 7 4 1 1 7 4 5", melody="1 1:.5 5:.5 5 4 | 4:1.5 2:.5 7,:2 | 1 1:.5 4:.5 6 4 | 5:3 r | 1' 7:.5 6:.5 5 3 | 4:1.5 2:.5 4:2 | 6 6:.5 1':.5 6 4 | 5:3 r",
             lead="flute", bass="1:1 1:.5 5:.5 1:1 5:1", arp="1 2 3 2 4 2 3 2", drums={"frame": "x..xo.x.x..xo.x.", "shaker": "xoxoxoxoxoxoxoxo"}),
        dict(chords="4 1 7 1 4 1 7 1", melody="1':3 6 | 5:3 3 | 4:2 7:2 | 1':3 r | 4':2 1' 6 | 5:2 1':2 | 2':1.5 1':.5 7 2 | 1:3 r", lead="horn",
             counter="4:4 | 3:4 | 2:4 | 3:4 | 6:4 | 5:4 | 4:4 | 5:4", bass="1:1 1:.5 5:.5 1:1 5:1", arp="1 2 3 2 4 2 3 2",
             drums={"kick": "x...x...x...x...", "frame": "x..xo.x.x..xo.x.", "shaker": "xoxoxoxoxoxoxoxo"}),
    ], loop=4, volume=76),
    Song("ash_falls", "Ashfall", 60, "D", "aeolian", [
        dict(chords="1 6 4 1 1 6 4 5", melody="1:1.5 5:.5 4 3 | 1:3 r | 4:1.5 3:.5 1 6, | 1:3 r | 5:1.5 4:.5 3 1 | 6:3 r | 4:1.5 3:.5 1 4 | 2:3 r",
             lead="horn", lead_vel=84, bass="1:4", pad="strings", pad_vel=52, drums={"tom": "o.......o......."}, arp="1 r r r 3 r r r", arp_on="bell", arp_vel=48),
        dict(chords="6 3 4 1 6 7 4/5 1", melody="1':4 | 7:2 5:2 | 6:1.5 5:.5 4 1 | 3:3 r | 1':2 3':2 | 2':3 r | 4 6 5 2 | 1:3 r", lead="flute", lead_vel=90,
             bass="1:4", pad="strings", pad_vel=54, drums={"tom": "o.......o......."}, arp="1 r 2 r 3 r 2 r", arp_on="bell", arp_vel=48),
    ], volume=76, reverb=60),
    Song("ice_age", "Mammoth Steppe", 72, "B", "aeolian", [
        dict(chords="1 6 3 7", bass="1:4", pad="strings", arp="1 2 3 4 3 2 4 3", arp_on="bell", arp_vel=50),
        dict(chords=THEME_CH, melody=THEME, lead="horn", bass="1:4", pad="strings", arp="1 2 3 4 3 2 4 3", arp_on="bell", arp_vel=50,
             drums={"kick": "x.......o......."}),
        dict(chords=TURN_CH, melody=TURN, lead="flute", counter="1:4 | 2:4 | 3:4 | 1:4 | 1:4 | 2:4 | 7,:4 | 7,:4", second="horn", bass="1:2 5:2",
             pad="strings", arp="1 2 3 4 3 2 4 3", arp_on="bell", arp_vel=50, drums={"kick": "x.....o.x.......", "tom": "............o.o."}),
    ], loop=4, volume=80, reverb=60),

    # ------------------------------------------------------------ battles
    Song("battle_wild", "Field Encounter", 152, "D", "aeolian", [
        dict(chords="1 1", bass="1:.5 1:.5 8:.5 1:.5 1:.5 5:.5 8:.5 5:.5", pad=None, drums={"tom": "x.x.x.x.xxx.xxxx", "swell": "x..............."}),
        dict(chords="1 1 6 7 1 1 6 5", melody="1:.5 5:1 4:.5 3 1 | 5:3 r | 1':.5 6:1 5:.5 4 3 | 2:3 r | 1:.5 5:1 4:.5 3 5 | 1':3 r | 1':.5 6:1 5:.5 6 1' | 7:3 r",
             lead="horn", bass="1:.5 1:.5 8:.5 1:.5 1:.5 5:.5 8:.5 5:.5", pad=None, arp="1 2 3 4 3 2 3 2", arp_on="square1", arp_vel=60, drums=CHASE, fill=CHASE_FILL),
        dict(chords="4 1 6 3 4 1 2 5", melody="4:1.5 6:.5 1':2 | 5:1.5 3:.5 1:2 | 6:1.5 1':.5 3':2 | 7:3 r | 4':1.5 3':.5 1' 6 | 5:2 1':2 | 2':1.5 1':.5 6 4 | 5:3 r",
             lead="strings", counter="1:4 | 1:4 | 3:4 | 3:4 | 1':4 | 5:4 | 4:4 | 2:4", second="horn", bass="1:.5 1:.5 8:.5 1:.5 1:.5 5:.5 8:.5 5:.5",
             pad=None, arp="1 2 3 4 3 2 3 2", arp_on="square1", arp_vel=60, drums=CHASE, fill=CHASE_FILL, lead_vel=114),
    ], loop=2, volume=80, reverb=30),
    Song("battle_review", "Peer Review", 144, "E", "dorian", [
        dict(chords="1 4", bass="1:.5 8:.5 1:.5 8:.5 5:.5 8:.5 1:.5 5:.5", pad=None, arp=PULSE, drums={"frame": "x..x..x.x..x.xxx", "swell": "x..............."}),
        dict(chords="1 4 1 4 3 7 4 5", melody="5:.5 5:.5 1' 7:.5 5:.5 4 | 6:2 4:2 | 5:.5 5:.5 1' 3':.5 2':.5 1' | 6:3 r | 5:.5 7:.5 2' 7 5 | 4:2 2:2 | 6:.5 4:.5 6 1' 6 | 7:3 r",
             lead="pluck", bass="1:.5 8:.5 1:.5 8:.5 5:.5 8:.5 1:.5 5:.5", pad="pad", pad_vel=44, drums=CHASE, fill=CHASE_FILL),
        dict(chords="4 1 7 1 4 1 7 5", melody="1':1.5 6:.5 4 6 | 5:2 3:2 | 2':1.5 7:.5 4 7 | 1':3 r | 4':1.5 1':.5 6 1' | 5:2 1':2 | 7:1.5 4:.5 2 4 | 5:3 r",
             lead="horn", counter="4:4 | 3:4 | 2:4 | 3:4 | 6:4 | 5:4 | 4:4 | 2:4", bass="1:.5 8:.5 1:.5 8:.5 5:.5 8:.5 1:.5 5:.5",
             pad=None, arp=ROLL, arp_on="square1", arp_vel=60, drums=CHASE, fill=CHASE_FILL),
    ], loop=2, volume=80, reverb=30),
    Song("battle_giant", "Something Huge", 126, "C", "phrygian", [
        dict(chords="1 1 2 1", bass="1:1.5 1:.5 1:1 1:1", pad="strings", drums={"kick": "x..x..x.x..x....", "tom": "x...........xxxx", "swell": "x..............."}),
        dict(chords="1 2 1 7 1 2 7 1", melody="1:2 5:2 | 4:1.5 2:.5 6:2 | 5:1.5 4:.5 3 1 | 2:3 r | 1':2 5:2 | 6:1.5 4:.5 2:2 | 4:1.5 2:.5 7, 2 | 1:3 r",
             lead="horn", bass="1:1.5 1:.5 1:1 1:1", pad="strings", arp="1 1 3 1 1 3 1 2", arp_on="square1", arp_vel=56,
             drums={"kick": "x..x..x.x..x..x.", "tom": "....x.......x.x.", "frame": "o.o.o.o.o.o.o.o."}, fill=CHASE_FILL, lead_vel=116),
        dict(chords="6 2 4 1 6 7 2 1", melody="1':3 6 | 4:3 2 | 6:1.5 4:.5 1':2 | 5:3 r | 3':2 1':2 | 2':2 7:2 | 6:1.5 4:.5 2 4 | 5:3 r", lead="strings",
             counter="6:4 | 6:4 | 4:4 | 3:4 | 1:4 | 2:4 | 4:4 | 3:4", second="horn", bass="1:.5 1:.5 1:.5 1:.5 1:.5 1:.5 1:.5 1:.5", pad=None,
             arp="1 1 3 1 1 3 1 2", arp_on="square1", arp_vel=56, drums={"kick": "x..x..x.x..x..x.", "tom": "....x.......x.x.", "frame": "o.o.o.o.o.o.o.o."}, fill=CHASE_FILL, lead_vel=114),
    ], loop=4, volume=84, reverb=40),
    Song("victory", "Logged", 116, "D", "ionian", [
        dict(chords="1 4", melody="1:.5 3:.5 5 1' 5 | 6:1.5 1':.5 6:2", lead="horn", bass="1 5 1 5", arp=PULSE, drums={"tom": "x.......x...x.x.", "swell": "x..............."}),
        dict(chords="1 5 6 4 1 5 4 1", melody="5:1.5 3:.5 1 3 | 2:2 5:2 | 3:1.5 2:.5 1 6, | 1:3 r | 5:1.5 3:.5 5 1' | 7:2 5:2 | 6:1.5 4:.5 6 4 | 5:3 r",
             lead="flute", bass="1:2 5:2", arp=PULSE, drums=SOFT),
    ], loop=2, volume=76),
    Song("researcher", "A Challenge", 132, "E", "dorian", [
        dict(chords="1 4 1 4", bass="1:1 r:.5 1:.5 5:1 1:1", pad=None, arp="1 r 3 r 4 r 3 r", arp_on="pluck", melody="5 1' r 5 | 6:2 r:2 | 5 1' r 2' | 1':2 r:2", lead="kalimba",
             drums={"clave": "x...x...x..x..x.", "kick": "x.......x......."}),
    ], volume=74),

    # ------------------------------------------------------------ deep time
    Song("descent", "Deep Time Runs On", 92, "D", "aeolian", [
        dict(chords="1 6 3 7 1 6 4 5", arp="1 2 3 4 5 4 3 2 1 2 3 4 5 4 3 2", arp_on="bell", arp_vel=58, bass="1:4", pad="strings",
             melody="1:3 5 | 4:2 3:2 | 5:3 3 | 2:3 r | 1':3 7 | 6:2 1':2 | 6:2 4:2 | 5:3 r", lead="flute", lead_vel=88, drums={"kick": "o...o...o...o..."}),
    ], volume=78, reverb=65),

    # ------------------------------------------------------------ jingles (lengths: sFanfares, src/sound.c)
    Song("jingle_level", "Grown", 180, "D", "ionian", [
        dict(chords="1", melody="1:.5 3:.5 5:.5 1':2.5", lead="pluck", bass="1:4", pad="pad")], loop=None, volume=90, player="SE2"),
    Song("jingle_item", "Found", 190, "D", "ionian", [
        dict(chords="4/5 1", melody="4:.5 6:.5 1' 2':1 7 | 1':4", lead="pluck", bass="1:2 1:2", pad="strings")], loop=None, volume=90, player="SE2"),
    Song("jingle_key", "A Real Find", 200, "D", "ionian", [
        dict(chords="1 4/5 1", melody="1:1.5 5:.5 4 3 | 4 6 5 7 | 1':4", lead="horn", bass="1:2 5:2", pad="strings", arp=PULSE)], loop=None, volume=90, player="SE2"),
    Song("jingle_descent", "Descended", 170, "D", "ionian", [
        dict(chords="6 4/5 1", melody="1:1.5 5:.5 4 3 | 4 6 5:1 7:1 | 1':4", lead="strings", bass="1:2 5:2", pad="pad", arp=ROLL, arp_on="bell")],
        loop=None, volume=90, player="SE2"),
    Song("jingle_rest", "Rested", 150, "G", "ionian", [
        dict(chords="1/4 1", melody="3 5 6:.5 5:.5 4 | 5:4", lead="kalimba", bass="1:2 1:2", pad="pad")], loop=None, volume=88, player="SE2"),
    Song("jingle_loss", "Lost", 140, "D", "aeolian", [
        dict(chords="4/5 1", melody="4 3 2:2 | 1:4", lead="horn", bass="1:2 1:2", pad="strings")], loop=None, volume=86, player="SE2"),
]
