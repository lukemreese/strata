@ Trackways (src/strata_tracks.c). Three print objects per trail, all with FLAG_TEMP_C, placed by
@ the `track=` key in tools/strata/maps/. The first print gives the size, the second the gait and
@ speed, the third (the freshest) the choice. No order is forced: a reader who skips ahead only
@ guesses. A wrong approach costs the trail until the next visit.

Strata_EventScript_Track1::
	lockall
	setvar VAR_0x8004, 0
	special Strata_TracksRead
	msgbox Strata_Text_TrackSize, MSGBOX_DEFAULT
	releaseall
	end

Strata_EventScript_Track2::
	lockall
	setvar VAR_0x8004, 1
	special Strata_TracksRead
	call Strata_EventScript_TrackGait
	releaseall
	end

Strata_EventScript_TrackGait::
	copyvar VAR_0x8005, VAR_RESULT
	msgbox Strata_Text_TrackStride, MSGBOX_DEFAULT
	switch VAR_0x8005
	case 0, Strata_EventScript_TrackWalked
	case 1, Strata_EventScript_TrackTrotted
	msgbox Strata_Text_TrackRan, MSGBOX_DEFAULT
	return

Strata_EventScript_TrackWalked::
	msgbox Strata_Text_TrackWalked, MSGBOX_DEFAULT
	return

Strata_EventScript_TrackTrotted::
	msgbox Strata_Text_TrackTrotted, MSGBOX_DEFAULT
	return

Strata_EventScript_Track3::
	lockall
	message Strata_Text_TrackFresh
	waitmessage
	dynmultichoice 0, 0, FALSE, 4, 0, DYN_MULTICHOICE_CB_NONE, Strata_Text_TrackWait, Strata_Text_TrackAhead, Strata_Text_TrackTrail, Strata_Text_TrackLeave
	closemessage
	goto_if_ge VAR_RESULT, 3, Strata_EventScript_TrackEnd
	copyvar VAR_0x8004, VAR_RESULT
	special Strata_TracksApproach
	goto_if_eq VAR_RESULT, FALSE, Strata_EventScript_TrackLost
	msgbox Strata_Text_TrackFound, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_TEMP_C
	dowildbattle
	call Strata_EventScript_TrackClear
	releaseall
	end

Strata_EventScript_TrackLost::
	msgbox Strata_Text_TrackLost, MSGBOX_DEFAULT
	switch VAR_0x8005
	case 0, Strata_EventScript_TrackLostWalk
	case 1, Strata_EventScript_TrackLostTrot
	msgbox Strata_Text_TrackLostRun, MSGBOX_DEFAULT
	goto Strata_EventScript_TrackLostEnd

Strata_EventScript_TrackLostWalk::
	msgbox Strata_Text_TrackLostWalk, MSGBOX_DEFAULT
	goto Strata_EventScript_TrackLostEnd

Strata_EventScript_TrackLostTrot::
	msgbox Strata_Text_TrackLostTrot, MSGBOX_DEFAULT
Strata_EventScript_TrackLostEnd::
	closemessage
	setflag FLAG_TEMP_C
	call Strata_EventScript_TrackClear
Strata_EventScript_TrackEnd::
	releaseall
	end

Strata_EventScript_TrackClear::
	special Strata_TracksClear
	return

Strata_Text_TrackSize:
	.string "A line of prints crosses the mud.\n"
	.string "Each one is {STR_VAR_1} long.\p"
	.string "By the size of the foot, its maker\n"
	.string "stands about {STR_VAR_2} at the hip.$"

Strata_Text_TrackStride:
	.string "The same foot lands every\n"
	.string "{STR_VAR_1}. Set against the leg, that\l"
	.string "is a speed of about {STR_VAR_2} km/h.$"

Strata_Text_TrackWalked:
	.string "Short, even steps: it was walking.\p"
	.string "It is at ease. If it came this way\n"
	.string "once, it may well come back.$"

Strata_Text_TrackTrotted:
	.string "A steady trot, in a straight line.\p"
	.string "It is on its way somewhere, and it\n"
	.string "won't turn unless it must.$"

Strata_Text_TrackRan:
	.string "Deep toes and long gaps: it ran.\p"
	.string "Something set it off. It can't keep\n"
	.string "that up, but it will be watching.$"

Strata_Text_TrackFresh:
	.string "The edges are still sharp. This one\n"
	.string "is fresh. How will you close in?$"

Strata_Text_TrackWait:
	.string "Wait downwind$"

Strata_Text_TrackAhead:
	.string "Get ahead of it$"

Strata_Text_TrackTrail:
	.string "Follow far back$"

Strata_Text_TrackLeave:
	.string "Leave it$"

Strata_Text_TrackFound:
	.string "There! You read it right.\n"
	.string "{STR_VAR_1}, and it hasn't seen you.$"

Strata_Text_TrackLost:
	.string "You wait, and look, and wait.\n"
	.string "The trail has gone cold.$"

Strata_Text_TrackLostWalk:
	.string "It was only walking, in no hurry.\n"
	.string "A still, downwind wait was the way.$"

Strata_Text_TrackLostTrot:
	.string "It was trotting straight ahead.\n"
	.string "You had to be there before it.$"

Strata_Text_TrackLostRun:
	.string "It was running scared. It needed\n"
	.string "room, and someone far behind it.$"
