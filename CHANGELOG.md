# Strata changelog

Newest first. The release note for each version is in `docs/` (v1.0: [docs/strata_release.md](docs/strata_release.md)).

## Unreleased

- **151 animals:** 64 new ones, from *Torosaurus*, *Ornithomimus* and an azhdarchid pterosaur at
  Hell Creek to *Smilodon*, ground sloths, mastodons, grizzlies and prairie rattlesnakes. New
  lineages: tapirs, brontotheres, beavers, taeniodonts, mesonychids and notharctine primates.
  Debated ones are in, with the debate on their EVIDENCE page.
- **Living food webs:** 30 wild maps keep a balance of small game, plant-eaters and hunters. What
  you catch or drive off tips it. Thin the hunters and shy animals come out; let prey build up and
  a big hunter moves in; keep walking and it settles. The field log on START says how it stands.
- **Trackways:** a trail of prints in eight maps. Size gives the maker's height, stride its gait and
  speed, and you choose how to close in. Read it right and you find the animal.
- **New music:** all of it. One theme descends through the ages: each layer plays it, or a tune built
  from it, in its own mode and instruments, and it comes home in a major key on today's prairie.
  Wild fights, reviews and giants have their own. No stock tune is left (sound effects still are).
- **People redrawn:** the battle portraits have proper stances, faces and builds.
- **Animals in view:** wild animals walk the maps. Hunters come at you, small ones bolt, the
  biggest ignore you. Some still hide in the cover.
- **Your lead walks with you.** Talk to it to see how it is doing. Fish and rays stay in their
  capsules.
- **Field notebook:** START > NOTES lists the animals of the map you're on and 18 field contracts,
  two per act: tip a food web, shape a lineage, survey what is left.
- **Herds and packs:** some animals are met two at a time. A herd closes ranks and a pack flanks,
  until you drive one off. The Codex says how good the evidence for groups is.
- **A second column:** after the ending, the rig can start the climb again with a colder or a
  greener climate from White River on. Different ground counts double and some lost lineages last.
  Your Codex comes along. It is a labelled what-if, not the record.
- **Options:** AUTO-RUN, and CHALLENGE (relaxed, normal or strict). MOVES on the TEAM menu opens an
  animal's moves, where it can relearn old ones.
- **Fixed:** three open badland maps never showed their wild land animals. Now they do.
- **Saves:** v1.0 saves do not work with this version. Start a new game.
- **Battle scenery:** every outdoor battle now has its layer's landscape behind it, from the
  Hell Creek forest to today's badlands, in place of the striped field. Ashfall's ash maps have
  their own, under falling ash.
- **Animals redrawn:** all have bodies shaded as one form, and fur, shaggy wool, hide, scales
  or feathers.
- **Balance:** Champsosaur, Taeniolabis, Coryphodon, Hyaenodon and Epicyon are harder. Rival
  researchers waste fewer turns, and Halvorsen's TEAM is two levels lower to make up for it.
- **Engine:** pokeemerald-expansion 1.17.3.

## v1.0 (2026-12-19)

The first complete release: nine acts from Hell Creek (66.04 Ma) to the Montana prairie today,
87 real animals with generated art and cries, lineages that descend or die out at each rig
load, the present-day story, and the credits roll. What is in it and how it was checked:
[docs/strata_release.md](docs/strata_release.md). The day-by-day record of the run-up:
[docs/strata_v1_log.md](docs/strata_v1_log.md).

### The refine pass (docs/strata_refine.md, R1-R20)

- **Maps:** garbled borders between maps with different tilesets fixed (R1). Jordan's store
  has its own sign and interior (R3).
- **No stock left on screen:** the Codex list, frame and pages (R2, R5), the rig's forecast and
  pressure chart (R6), the bag as a field pack (R7), medicine icons (R8), the title screen's
  rock column (R9), the TEAM, summary, options and battle boxes (R18), the field card's portrait
  (R19), the naming screen's banner (R20), and every player picture a player can reach (R14).
  Sweeps of one shot per reachable screen and map (R4, and again for v1.0) found the rest:
  the PC and battle text now say TEAM and researcher, not party and Trainer.
- **The West wall map** is recoloured for each act's world (R10).
- **Animals:** Miacis, Hesperocyon and Protictis can be told apart at 1x (R11). Ten small
  mammals have their own end-on walking views (R12).
- **Field views seen in game:** the warp arrow and the wall-map head for both players. A field
  move used out of battle now says so in Strata's words, not "badge" (R13).
- **Text:** a read-through of the intro, the interludes, the camp, the Field Station, Jordan
  and the ranch. Repeats are gone, one wrong number is fixed, Strata's prose uses British
  spelling throughout, and Dale now sends the player back to the rig (R15, R16).
- **The first twenty minutes** play from new game to the end of act 1 with no debug help (the
  `first_twenty` scenario). Running from the act 1 Tyrannosaurus now always works, as its text
  promises. Before, a slow Lv 5 TEAM could fail to get away and white out (R16).
- **Balance:** all three starter lines rechecked against every boss, set piece and peer review
  (R17).
