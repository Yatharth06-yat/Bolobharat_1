import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Vocab:
    yes: set[str] = field(default_factory=set)
    no: set[str] = field(default_factory=set)
    weak: set[str] = field(default_factory=set)
    filler: set[str] = field(default_factory=set)


# General multilingual confirmations
COMMON_YES = {
    "haan", "ha", "haa", "han", "yes", "yeah", "yep", "sure", "ok", "okay",
    "theek", "thik", "bilkul", "sahi", "chalega", "kar do", "order kar do",
    "book kar do", "confirm", "confirmed", "place order", "book cab", "proceed",
    "done", "ha ji", "haanji", "ho", "hoy", "aaho", "sahi hai", "theek hai"
}

COMMON_NO = {
    "nahi", "na", "nahin", "no", "nope", "cancel", "mat karo", "ruko",
    "stop", "rahne do", "rehne do", "nako", "nathi", "change", "galat"
}

BUT = {"lekin", "magar", "par", "but", "pun", "pan", "parantu"}

VOCAB_MAP: dict[str, Vocab] = {
    "hi-IN": Vocab(
        yes={"haan", "han", "ha", "haa", "theek hai", "sahi hai", "bilkul", "kar do", "yes", "ok", "haanji"},
        no={"nahi", "nahin", "na", "mat karo", "ruko", "cancel", "no", "rehne do"},
        weak={"theek", "achha", "sahi", "chalega"},
        filler={"ji", "bhai", "bhaiya", "sir", "please", "zara"}
    ),
    "en-IN": Vocab(
        yes={"yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "proceed", "do it", "please do", "place"},
        no={"no", "nope", "cancel", "stop", "dont", "wait", "hold on", "reject"},
        weak={"fine", "alright", "go ahead"},
        filler={"please", "thanks", "assistant"}
    ),
    "mr-IN": Vocab(
        yes={"ho", "hoya", "chala", "bara", "nakki", "kara", "yes", "ok", "chalel"},
        no={"nahi", "nako", "nakoch", "thamba", "cancel", "no"},
        weak={"bara ahe", "thik ahe"},
        filler={"re", "ji", "kaka"}
    ),
    "gu-IN": Vocab(
        yes={"ha", "haa", "haji", "barabar", "chalse", "saru", "yes", "ok", "kari dyo"},
        no={"na", "nahi", "nathi", "ubha raho", "cancel", "no", "rahva dyo"},
        weak={"saru", "barabar"},
        filler={"bhai", "ji"}
    )
}


def tokens(text: str) -> list[str]:
    clean = re.sub(r"[^\w\s]", " ", text.lower())
    return [w for w in clean.split() if w]


def vocab_for(lang_code: Optional[str] = None) -> Vocab:
    if lang_code and lang_code in VOCAB_MAP:
        return VOCAB_MAP[lang_code]
    return Vocab(yes=COMMON_YES, no=COMMON_NO, weak={"ok", "sure", "theek"}, filler={"ji", "please"})
