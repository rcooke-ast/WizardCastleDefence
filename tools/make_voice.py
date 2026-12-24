"""Make every voice clip ahead of time (Stage 3, Task 3).

The game makes any clip it needs by itself, the first time it is needed,
so this is never required. It is handy after changing the voice or many
lines, so the friend never pauses the first time a line comes up.

Run it from the project folder, in the py313 environment (put ``conda
run -n py313`` in front of each command):

    python -m tools.make_voice                 # make every missing clip
    python -m tools.make_voice --check         # count what is missing
    python -m tools.make_voice --voice Daniel  # for another voice
    python -m tools.make_voice --tidy          # delete clips not needed

The clips go in assets/audio/voice/, which git ignores. Changing a line
in config/script.toml leaves its old clip behind, so --tidy deletes
every clip that no line needs now, in any voice a player can choose.
Clips for names children have typed go too, and are made again when
they are next needed. The folder can even be emptied: every clip is
simply made again.
"""

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from wizardcastle import config
from wizardcastle.speech import names, script as scripts, voice as voices

WORKERS = 4


def everything_to_say() -> list[scripts.Speech]:
    """Every line for every friend, and every fact and number, once."""
    script = scripts.load_script()
    characters = config.load_characters()
    speeches = scripts.every_fact_speech()
    for friend in characters.approved_friends():
        player = names.player_gaps(friend)
        speeches += names.every_line(script, characters, player)
    unique = {}
    for speech in speeches:
        unique.setdefault(speech.spoken, speech)
    return list(unique.values())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--voice', help='a voice other than the default')
    parser.add_argument('--tidy', action='store_true')
    args = parser.parse_args(argv)

    tuning = config.load_tuning()
    if args.tidy:
        maker = voices.ClipMaker(workers=0)
        speeches = everything_to_say()
        keep = {
            maker.path(voice, tuning.voice_words_per_minute, s.spoken)
            for voice in tuning.voice_choices
            for s in speeches
        }
        print(f'Deleted {maker.tidy(keep)} clips no line needs now.')
        return 0
    voice = args.voice or tuning.voice_default
    rate = tuning.voice_words_per_minute
    if voice not in voices.installed_voices():
        print(f'The voice "{voice}" is not on this Mac.')
        return 1
    maker = voices.ClipMaker(workers=0)
    speeches = everything_to_say()
    missing = [
        s for s in speeches if maker.ready(voice, rate, s.spoken) is None
    ]
    print(
        f'{voice}, {rate} words a minute: {len(speeches)} clips, '
        f'{len(missing)} still to make.'
    )
    if args.check or not missing:
        return 0

    started = time.time()
    with ThreadPoolExecutor(WORKERS) as pool:
        made = pool.map(
            lambda s: maker.make_now(voice, rate, s.spoken), missing
        )
        for number, path in enumerate(made, start=1):
            if path is None:
                print('  could not make one clip (see the warning above)')
            if number % 100 == 0 or number == len(missing):
                print(f'  {number} of {len(missing)} made')
    print(f'Done in {time.time() - started:.0f} seconds.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
