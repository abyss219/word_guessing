#!/usr/bin/env python3
import random
import sys
import os
from datetime import datetime

# --- Config ---
WORD_LENGTH = 5
MAX_GUESSES = 6

# Small built-in word list (answers + valid guesses). Feel free to add more.
WORDS = """
adore alarm album alpha amber angle apple apron armed aroma arrow atlas audio audit bacon badge basil beach beard beast berry
bingo black blade blaze bloom board boast bonus brave brick bride brink brisk brook brown brush buddy build cable camel canoe
cargo carve catch cedar champ chart charm chase cheer chest chill choir chore cider claim clang clean clear clerk climb cloak
clock clone close cloud cluck coach coast cocoa comet comma coral corgi couch craft crane crate crave crazy creek crepe crisp
crown crush crypt curry curve daily dairy dance dandy dairy death debug decal depth diner diner dizzy dodge donut dough drank
dream dress drift drill drink drive drone drown drum dusk eager eagle early earth easel eaten edgy eelsy eight elbow elder
elite email ember empty enemy enjoy enter entry equal error earthy faith false fancy feast fiber field fifty fight final first
flair flame flash fleet flick fling flint floor flour flush flyer foamy focus forge forth found frame fresh fried fringe frost
frown fruit gauge gecko ghost giant giddy giraffe glean glide gloom glory glove gluey golfy grace grand grape graph grasp grate
green grief grinny groan group grove grown guard guest guide habit happy hardy harvest haste hazel heart heavy hinge hobby honey
honor hoppy horse hotel house human humor hushy igloo ivory jazzy joker judge juicy jumbo kneel knock known label labor lapse
laser laugh layer leafy learn lemon level light limit linen liver loafy local logic loose lucky lunar lunch magic maple march
match maybe medic melon mercy metal meter micro milky mimic miner minor minus mocha model money month moody motor mouse movie
music nacho noble noisy north nosey novel nurse ocean olive omega onion opera orbit order other otter ounce paint panda panel
panic paper parka party peach pearl phase phone photo piano piece pinto pizza place plain plane plant plate plead plush point
polar porch power press price pride prime prism prize queen query quick quiet quilt radar radio rainy raise rally ranch range
rapid ratio razor reach ready realm relax reply retro rhyme right rinse river roast robin robot rocky rogue royal rugby rural
salsa sandy satin sauce scale scene scent scope score scout screw scroll scrub sedan sense serve seven shade shady shaft shape
share shark sharp shear sheik shelf shine shiny shirt shock shout shrub sigma silky since siren skill skimp skirt skull skunk
slack slate slick slide slime sling slope sloth slump small smart smell smile smirk smoke snack snare sneak snipe snipe snoop
snowy soapy solar solid solve sonic sorry sound south space spade spark spear spicy spike spire split spoil spoke sport stack
stage stain stake stale stall stand stared start stash state stead steam steel steep stein stern stick stiff still sting stock
stony stood stool story stove strap straw stray strip stuck study stuff style sugar sunny super swirl sword syrup table tasty
teach teddy tempo tenet thank their theme there thick thief thigh thing think third thorn those three throw thumb tidy tiger
tight timer tired toast today token tomato tonic tooth topic torch total touch tough towel tower trace track trade trail train
trait trance trash treat trend trial trick truce truer truss truth tulip tunic turbo tutor twine twist uncle under union unity
urban utile valid value vapor vault viper visit vowel wacky whale wheat where which while whisk white whole widen windy wings
witty woman world worry worth would wound woven wrist yacht yearn yeast yield young youth zebra
""".split()

# A smaller answer list so difficulty feels fair; guaranteed to be in WORDS.
ANSWERS = [w for w in [
    "adore","apple","bacon","beach","brave","clock","crane","dream","ember","frost",
    "glory","grape","honey","lemon","magic","maple","melon","mocha","nurse","olive",
    "pearl","photo","piano","prize","quiet","robot","shark","smile","spice","spike",
    "spoon","sport","stack","steam","stone","story","syrup","tiger","toast","tower",
    "trail","trick","truth","uncle","valid","vapor","visit","whale","witty","world"
] if w in WORDS and len(w) == WORD_LENGTH]

# ANSI color helpers
RESET = "\x1b[0m"
BOLD = "\x1b[1m"
# Backgrounds: green = correct, yellow = present, gray = miss
BG_GREEN = "\x1b[42m"
BG_YELLOW = "\x1b[43m"
BG_GRAY = "\x1b[100m"
FG_WHITE = "\x1b[97m"

def colored_box(letter, status):
    """status: 'correct' | 'present' | 'miss'"""
    if not sys.stdout.isatty():
        return letter.upper()
    bg = {"correct": BG_GREEN, "present": BG_YELLOW, "miss": BG_GRAY}[status]
    return f"{BOLD}{FG_WHITE}{bg} {letter.upper()} {RESET}"

def score_guess(guess, answer):
    """Return list of statuses per letter: 'correct', 'present', or 'miss'."""
    result = ["miss"] * len(guess)
    a_counts = {}

    # First pass: mark correct, count remaining letters in answer
    for i, (g, a) in enumerate(zip(guess, answer)):
        if g == a:
            result[i] = "correct"
        else:
            a_counts[a] = a_counts.get(a, 0) + 1

    # Second pass: mark present if letter exists elsewhere
    for i, g in enumerate(guess):
        if result[i] != "correct" and a_counts.get(g, 0) > 0:
            result[i] = "present"
            a_counts[g] -= 1
    return result

def print_board(history):
    os.system("")  # enable ANSI on Windows terminals that support it
    print()
    for guess, statuses in history:
        row = " ".join(colored_box(ch, st) for ch, st in zip(guess, statuses))
        print(row)
    for _ in range(MAX_GUESSES - len(history)):
        # empty rows
        print(" ".join(colored_box(" ", "miss") for _ in range(WORD_LENGTH)))
    print()

def get_seed():
    # Deterministic daily word unless user passes a seed on the command line
    if len(sys.argv) > 1:
        try:
            return int(sys.argv[1])
        except ValueError:
            return abs(hash(sys.argv[1])) % (10**9+7)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    return abs(hash(today)) % (10**9+7)

def pick_answer():
    rng = random.Random(get_seed())
    return rng.choice(ANSWERS)

def main():
    answer = pick_answer()
    history = []
    tried = set()

    print(f"{BOLD}Mini Wordle ({WORD_LENGTH} letters, {MAX_GUESSES} guesses){RESET}")
    print("Type a guess and press Enter. Only real words allowed.")
    print("Color hints: green=right spot, yellow=wrong spot, gray=not in word.")
    print("Tip: pass a custom seed, e.g. `python mini_wordle.py friday` for a new puzzle.\n")

    for attempt in range(1, MAX_GUESSES + 1):
        while True:
            guess = input(f"Guess {attempt}/{MAX_GUESSES}: ").strip().lower()
            if len(guess) != WORD_LENGTH:
                print(f"Please enter exactly {WORD_LENGTH} letters.")
                continue
            if guess not in WORDS:
                print("Not in word list. Try another word.")
                continue
            break

        statuses = score_guess(guess, answer)
        history.append((guess, statuses))
        tried.add(guess)
        print_board(history)

        if guess == answer:
            print(f"{BOLD}You got it in {attempt}!\nAnswer: {answer.upper()}{RESET}")
            return

    print(f"{BOLD}Out of guesses! The word was {answer.upper()}.{RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
