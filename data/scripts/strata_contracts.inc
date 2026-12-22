@ Field contracts (src/strata_contracts.c): said on the step a contract is met.

Strata_EventScript_ContractMet::
	lockall
	playse SE_SUCCESS
	msgbox Strata_Text_ContractMet, MSGBOX_DEFAULT
	releaseall
	end

Strata_Text_ContractMet:
	.string "A field contract is done.\n"
	.string "File it in START, NOTES.$"
