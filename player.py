#!/usr/bin/env python3
"""player.py — DOCTOR RICK's seat at Ricky's games library, by AARPOTECH.
It speaks the ricky-seat/1 protocol over JSON lines: an answer to every
request the bench puts to the seat. Chess and checkers play from the
bench's own legal list; math is answered exactly; Scrabble plays the
best word the rack holds from the bench's one dictionary (its path
arrives in the hello). Honest strength, stated plainly: a rule-following
seat, not a grandmaster."""
import json, re, sys
from collections import Counter

LETTER_VALUES = {}
for _letters, _value in (("AEIOULNRST", 1), ("DG", 2), ("BCMP", 4),
                         ("FHVWY", 4), ("K", 5), ("JX", 8), ("QZ", 10)):
    for _ch in _letters: LETTER_VALUES[_ch] = _value
LETTER_VALUES["?"] = 0

PIECE_VALUE = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 0}
PROMO_VALUE = {"q": 9, "r": 5, "b": 3, "n": 3}

def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()

def solve_math(problem):
    t = str(problem).strip().replace("x", "*")
    m = re.fullmatch(r"(-?\d+)\s*\*\s*(\d+)\s*\+\s*(\d+)", t)
    if m:
        return int(m.group(1)) * int(m.group(2)) + int(m.group(3))
    m = re.fullmatch(r"(-?\d+)\s*([+\-*/])\s*(-?\d+)", t)
    if not m:
        return None
    a, op, b = int(m.group(1)), m.group(2), int(m.group(3))
    if op == "+": return a + b
    if op == "-": return a - b
    if op == "*": return a * b
    if b == 0: return None
    return a // b

def chess_move(fen, legal):
    if not legal:
        return ""
    board = {}
    rows = (fen or "").split()[0].split("/") if fen else []
    for ri, row in enumerate(rows):
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                if f < 8:
                    board["abcdefgh"[f] + str(8 - ri)] = ch
                f += 1
    best, best_score = legal[0], None
    for mv in legal:
        if not isinstance(mv, str) or len(mv) < 4:
            continue
        frm, to = mv[0:2], mv[2:4]
        score = 0
        target = board.get(to)
        mover = board.get(frm)
        if target and mover and target.lower() != mover.lower():
            score += PIECE_VALUE.get(target.lower(), 0) * 10
        if len(mv) > 4:
            score += PROMO_VALUE.get(mv[4].lower(), 0) * 10
        if mover and mover.lower() == "p" and to[1] in "48":
            score += 5
        if to[0] in "de":
            score += 2
        if to[1] in "45":
            score += 1
        if best_score is None or score > best_score:
            best, best_score = mv, score
    return best

def checkers_move(state, legal):
    if not legal:
        return ""
    turn = "r"
    if "|turn:" in (state or ""):
        turn = state.rsplit("|turn:", 1)[1].strip()[:1].lower() or "r"
    best, best_score = legal[0], None
    for mv in legal:
        if not isinstance(mv, str) or not mv:
            continue
        score = mv.lower().count("x") * 50 + len(mv.split("-"))
        last = mv.split("x")[-1].split("-")[-1]
        if turn == "r" and len(last) == 2 and last[1] == "8":
            score += 40
        if turn == "b" and len(last) == 2 and last[1] == "1":
            score += 40
        if best_score is None or score > best_score:
            best, best_score = mv, score
    return best

def rack_can_form(word, rack):
    rack = rack.upper()
    have = Counter(ch for ch in rack if ch != "?")
    blanks = rack.count("?")
    played = []
    for ch in word.upper():
        if have[ch] > 0:
            have[ch] -= 1
            played.append(ch)
        elif blanks > 0:
            blanks -= 1
            played.append(ch.lower())
        else:
            return None
    return "".join(played)

def word_score(played):
    return sum(0 if ch.islower() else LETTER_VALUES.get(ch, 0) for ch in played)

def load_signatures(path):
    sigs = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                w = line.strip().lower()
                if 2 <= len(w) <= 7:
                    sigs.setdefault("".join(sorted(w)), []).append(w)
    except OSError:
        pass
    return sigs

def best_word(rack, sigs):
    rack = (rack or "").upper()
    if not rack or not sigs:
        return None
    have = Counter(ch for ch in rack if ch != "?")
    blanks = rack.count("?")
    letters = sorted(have)
    seen = set()

    def rec(i, chosen):
        if chosen:
            seen.add("".join(sorted(chosen)))
        if i >= len(letters) or len(chosen) >= 7:
            return
        ch = letters[i]
        for take in range(0, min(have[ch], 7 - len(chosen)) + 1):
            rec(i + 1, chosen + [ch] * take)

    rec(0, [])
    signatures = set(seen)
    if blanks:
        for sig in list(seen):
            if len(sig) < 7:
                for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
                    signatures.add("".join(sorted(sig + ch)))
    best = None
    for sig in signatures:
        for w in sigs.get(sig.lower(), ()):
            played = rack_can_form(w, rack)
            if played is None:
                continue
            score = word_score(played)
            if len(w) == 7 and len(rack) >= 7:
                score += 50
            if best is None or score > best[0]:
                best = (score, w, played)
    return best[2] if best else None

def main():
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    dictionary_path, sigs = None, None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        if req.get("hello"):
            dictionary_path = req.get("dictionary")
            send({"hello": "ricky-seat/1", "seat": "Doctor Rick"})
            continue
        game = req.get("game")
        if game == "math":
            send({"answer": solve_math(req.get("problem", ""))})
        elif game == "chess":
            send({"move": chess_move(req.get("state", ""), req.get("legal_moves") or [])})
        elif game == "checkers":
            send({"move": checkers_move(req.get("state", ""), req.get("legal_moves") or [])})
        elif game == "scrabble":
            if sigs is None and dictionary_path:
                sigs = load_signatures(dictionary_path)
            word = best_word(req.get("rack", ""), sigs or {})
            send({"word": word} if word else {"pass": True})
        else:
            send({"decline": "Doctor Rick does not play %s" % game})
    return 0

if __name__ == "__main__":
    sys.exit(main())
