"""Hear the friend's voice: samples, and a listening list (Stage 3).

Run it from the project folder, in the py313 environment (put
``conda run -n py313`` in front of each command):

    python -m tools.voice_sample              # the voices to choose
    python -m tools.voice_sample --all        # every English voice
    python -m tools.voice_sample --listening  # the listening list

Add --play to hear the clips straight away. Either way, numbered copies
of the clips go in assets/audio/voice/samples/ or listening/, one folder
for each voice, to open in Finder and play in any order.

The samples say the same few lines in each voice, so voices can be
compared by ear. The listening list, in the default voice, has the
things most worth checking: some facts, the numbers that are easiest
to mishear, every name, and a whole explanation.
"""

import argparse
import re
import shutil
import subprocess
import sys

from wizardcastle import config, paths
from wizardcastle.speech import names, script as scripts, voice as voices
from wizardcastle.speech.script import Speech


def samples(script, characters) -> list[tuple[str, Speech]]:
    """The same few lines, to compare voices."""
    friend = characters.approved_friends()[0]
    player = names.player_gaps(friend, my_wizard='Rowan')
    return [
        ('welcome', script.speech('back.welcome', **player)),
        ('question', scripts.fact(6, 7)),
        ('answer', scripts.answer(6, 7)),
        ('counting', scripts.explanation(3, 7)[1]),
        ('cheer', script.speech('cheer.well_done')),
        ('names', Speech.same('Mo, Tam, and Kit.')),
    ]


def listening(script, characters) -> list[tuple[str, Speech]]:
    """The things most worth listening to, in the default voice."""
    items = []
    for first, second in ((1, 1), (6, 7), (7, 8), (9, 6), (12, 12)):
        items.append((f'fact_{first}x{second}', scripts.answer(first, second)))
    for small, big in ((13, 30), (14, 40), (15, 50), (16, 60), (18, 80)):
        items.append((f'number_{small}', scripts.number(small)))
        items.append((f'number_{big}', scripts.number(big)))
    items.append(('number_144', scripts.number(144)))
    for wizard in characters.wizards:
        items.append(
            (
                f'wizard_{wizard.name}',
                names.name(wizard.name, wizard.sounds_like),
            )
        )
    for friend in characters.approved_friends():
        gaps = names.player_gaps(friend)
        items.append((f'friend_{friend.kind}', gaps['friend_kind']))
    for number, speech in enumerate(scripts.explanation(6, 7)):
        items.append((f'explain_6x7_{number:02}', speech))
    items.append(
        (
            'coming_back',
            script.speech(
                'battle.coming_back', **names.returning_gaps(characters, 2)
            ),
        )
    )
    items.append(
        (
            'turn_around',
            script.speech(
                'help.turn_around',
                fact=scripts.fact(6, 7),
                turned=scripts.fact(7, 6),
            ),
        )
    )
    items.append(('goodbye', script.speech('pause.goodbye')))
    return items


def english_voices() -> list[str]:
    listing = subprocess.run(
        ['say', '-v', '?'], capture_output=True, text=True, check=True
    ).stdout
    return list(voices.parse_voices(listing, language='en_'))


def make(voice, rate, items, kind: str, play: bool) -> None:
    maker = voices.ClipMaker(workers=0)
    folder = paths.voice_dir() / kind / re.sub(r'\W+', '_', voice).strip('_')
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    print(f'{voice}: {folder}')
    for number, (label, speech) in enumerate(items, start=1):
        path = maker.make_now(voice, rate, speech.spoken)
        if path is None:
            print(f'  {label}: could not be made')
            continue
        name = re.sub(r'\W+', '_', label)
        shutil.copy(path, folder / f'{number:02}_{name}.wav')
        if play:
            print(f'  {label}: {speech.caption}')
            subprocess.run(['afplay', str(path)], check=False)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--listening', action='store_true')
    parser.add_argument('--play', action='store_true')
    args = parser.parse_args(argv)

    tuning = config.load_tuning()
    script = scripts.load_script()
    characters = config.load_characters()
    rate = tuning.voice_words_per_minute
    installed = voices.installed_voices()
    if args.listening:
        chosen = [tuning.voice_default]
        items = listening(script, characters)
        kind = 'listening'
    else:
        chosen = english_voices() if args.all else list(tuning.voice_choices)
        items = samples(script, characters)
        kind = 'samples'
    for voice in chosen:
        if voice not in installed:
            print(f'The voice "{voice}" is not on this Mac.')
            continue
        make(voice, rate, items, kind, args.play)
    return 0


if __name__ == '__main__':
    sys.exit(main())
