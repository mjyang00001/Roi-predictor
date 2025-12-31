import re


CRASH_PATTERNS = [
    r"crash\w*",
    r"freez\w*",
    r"force clos\w*",
    r"shut\w* down",
    r"stuck",
    r"hang\w*",
    r"black screen",
    r"white screen",
    r"blank screen",
    r"won'?t open",
    r"can'?t open",
    r"keeps? closing",
    r"kick\w* (me )?out",
    r"error\w*",
    r"fail\w* to (open|load|start)",
    r"bug\w*",
    r"glitch\w*",
    r"janky",
    r"broken",
    r"not work\w*",
    r"doesn'?t work",
]


LOGIN_PATTERNS = [
    r"log\s?in",
    r"sign\s?in",
    r"log\s?on",
    r"password\w*",
    r"username\w*",
    r"credential\w*",
    r"face\s?id",
    r"touch\s?id",
    r"fingerprint\w*",
    r"biometric\w*",
    r"locked out",
    r"lock\w* out",
    r"can'?t (log|sign) in",
    r"won'?t let me (log|sign) in",
    r"2fa",
    r"mfa",
    r"two.?factor",
    r"verification code",
    r"security code",
    r"reset pass\w*",
    r"forgot pass\w*",
    r"change pass\w*",
    r"update loop",
    r"infinite loop",
    r"keeps asking (me )?to",
    r"identity verif\w*",
    r"verify.*over and over",
]


MOBILE_DEPOSIT_PATTERNS = [
    r"deposit\w*",
    r"check\w*",
    r"mobile deposit",
    r"photo\w*",
    r"camera",
    r"scan\w*",
    r"image\w*",
    r"capture\w*",
    r"snap\w*",
    r"picture\w*",
    r"take (a )?photo",
    r"endorse\w*",
    r"void",
    r"auto.?capture",
    r"blur\w*",
    r"edge\w*",
    r"detect\w*",
    r"focus\w*",
    r"won'?t (detect|read|recognize)",
    r"can'?t (detect|read|recognize)",
    r"(doesn'?t|won'?t) (accept|take)",
    r"reject\w* (my )?check",
]


PERFORMANCE_PATTERNS = [
    r"slow\w*",
    r"lag\w*",
    r"takes? forever",
    r"taking forever",
    r"timeout\w*",
    r"time out",
    r"timed out",
    r"load\w* (forever|slow|too long)",
    r"still loading",
    r"keep\w* loading",
    r"sluggish",
    r"clunky",
    r"unresponsive",
    r"not responding",
    r"delayed",
    r"spinning wheel",
    r"loading wheel",
    r"circle of death",
]


FRUSTRATION_PATTERNS = [
    r"frustrat\w*",
    r"annoy\w*",
    r"ridiculous\w*",
    r"pathetic",
    r"terrible",
    r"horrible",
    r"awful",
    r"nightmare",
    r"disaster",
    r"hate\w*",
    r"worst",
    r"worst app",
    r"trash\w*",
    r"garbage",
    r"useless\w*",
    r"worthless",
    r"junk\w*",
    r"crap\w*",
    r"waste of time",
    r"waste of money",
    r"wast\w* (my )?(time|money)",
    r"angry",
    r"mad",
    r"pissed",
    r"infuriat\w*",
]


SATISFACTION_PATTERNS = [
    r"love\w*",
    r"like\w*",
    r"great",
    r"excellent",
    r"amazing",
    r"awesome",
    r"fantastic",
    r"wonderful",
    r"outstanding",
    r"perfect\w*",
    r"best",
    r"flawless\w*",
    r"smooth\w*",
    r"easy",
    r"simple",
    r"straight.?forward",
    r"convenient\w*",
    r"user.?friendly",
    r"fast",
    r"quick\w*",
    r"helpful\w*",
    r"useful\w*",
    r"seamless\w*",
    r"effortless\w*",
    r"recommend\w*",
    r"highly recommend",
]


SWITCHING_PATTERNS = [
    r"switch\w* to",
    r"switching banks?",
    r"moved to",
    r"moving to",
    r"left for",
    r"leaving for",
    r"going (back )?to",
    r"clos\w* (my |the )?account",
    r"closing (my |the )?account",
    r"closed (my )?account",
    r"moving (my |all my )?money",
    r"transferr\w* (my |all my )?money",
    r"tak\w* my money",
    r"open\w* (an )?account (with|at)",
    r"done with",
    r"fed up",
    r"had enough",
    r"can'?t take",
]


UPDATE_PATTERNS = [
    r"(after |since |new )?update\w*",
    r"new version",
    r"latest version",
    r"after (the )?updat\w*",
    r"since (the )?updat\w*",
    r"recent update",
    r"last update",
    r"updated the app",
]


TRANSFER_PATTERNS = [
    r"transfer\w*",
    r"send money",
    r"send\w* (funds|payment)",
    r"payment\w*",
    r"pay\w*",
    r"zelle",
    r"venmo",
    r"bill pay",
    r"pay\w* bill",
    r"autopay",
    r"wire",
    r"ach",
]


CUSTOMER_SERVICE_PATTERNS = [
    r"customer service",
    r"customer support",
    r"support",
    r"help desk",
    r"tech support",
    r"technical support",
    r"call\w* (customer service|support|bank)",
    r"phone support",
    r"contact\w*",
    r"representat\w*",
    r"agent\w*",
]


NEGATION_WORDS = [
    "not",
    "no",
    "never",
    "without",
    "rarely",
    "hardly",
    "n't",
    "didn't",
    "doesn't",
    "don't",
    "won't",
    "can't",
    "isn't",
    "aren't",
    "wasn't",
    "weren't",
    "no longer",
    "not anymore",
]


ALL_PATTERN_CATEGORIES = {
    'crash': CRASH_PATTERNS,
    'login': LOGIN_PATTERNS,
    'mobile_deposit': MOBILE_DEPOSIT_PATTERNS,
    'performance': PERFORMANCE_PATTERNS,
    'frustration': FRUSTRATION_PATTERNS,
    'satisfaction': SATISFACTION_PATTERNS,
    'switching': SWITCHING_PATTERNS,
    'update': UPDATE_PATTERNS,
    'transfer': TRANSFER_PATTERNS,
    'customer_service': CUSTOMER_SERVICE_PATTERNS
}


def get_compiled_patterns():
    """Compile all regex patterns for faster matching"""
    compiled = {}
    for category, patterns in ALL_PATTERN_CATEGORIES.items():
        combined_pattern = '|'.join(patterns)
        compiled[category] = re.compile(combined_pattern, re.IGNORECASE)
    return compiled