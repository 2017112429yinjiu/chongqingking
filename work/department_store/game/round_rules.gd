extends RefCounted

const HIDING := 45.0
const PICK_TIME := 10.0
const SEARCH := 210.0
const FRENZY := 30.0
const MASTER_FRENZY := 45.0
const SHUFFLE_AT := 120.0
const SHUFFLE_WARNING := 8.0
const ROUNDS := 4
const WHISTLE_BONUS := 5
const WHISTLE_SCORE_INTERVAL := 5.0

static func frenzy_seconds(job: String) -> float:
	return MASTER_FRENZY if job=="火力大师" else FRENZY
