import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _GATE, _N, _at, _auto, _cfg, _chorus, _delay, _filt, _on, _psy_bass, _reverb,
    _rolling, _vel, _vel_flat, _vel_groove, _vel_kick, _vel_roll,
)
from genre_trainer.generators.psytrance_generator import _CLOSED_HATS, _FILLS, _KICKS, _OPEN_HATS, _ROLL_LEVELS

# ---------------------------------------------------------------------------
# BASSES — the same gated roll as psytrance, but it follows a chord change: the
# second bar (or its second half) moves to the flat six or flat seven and comes
# home. That movement under a big lead is the happy, morning sound of full-on.
# ---------------------------------------------------------------------------
_BRIGHT = _psy_bass(150, 4.6, 0.07, hold=0.4)
_ROUND = _psy_bass(120, 4.4, 0.06, hold=0.3)


def _bar_two(note: str, start: int = 16, end: int = 32) -> dict[int, str]:
    return {i: note for i in range(start, end) if i % 4 != 0}


_BASSES = [
    # i – VI: a whole bar on the flat six
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _BRIGHT, [], _rolling('A1', _bar_two('F1'))),
    # i – VII: a whole bar a tone down
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _ROUND, [], _rolling('A1', _bar_two('G1'))),
    # i – VI – VII: two beats each, climbing back home
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _BRIGHT, [],
         _rolling('A1', {**_bar_two('F1', 16, 24), **_bar_two('G1', 24, 32)})),
    # i – iv: the last two beats lift to the fourth
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _ROUND, [], _rolling('A1', _bar_two('D2', 24, 32))),
    # One root with octave lifts — for the tracks where the lead carries the changes
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _BRIGHT, [], _rolling('A1', {7: 'A2', 15: 'A2', 23: 'A2', 31: 'A2'})),
]

# ---------------------------------------------------------------------------
# LEADS — the big tune. Detuned saw stacks, wide open, singing in natural minor
# over 8th notes with held notes on the strong beats; little resonance, so they
# read as a melody rather than as an acid squelch. Root-heavy for key coherence.
# ---------------------------------------------------------------------------
_SUPERSAW = {
    'oscillator': {'type': 'fatsawtooth', 'count': 3, 'spread': 28},
    'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -12},
    'envelope': {'attack': 0.005, 'decay': 0.2, 'sustain': 0.6, 'release': 0.12},
    'filterEnvelope': {'attack': 0.005, 'decay': 0.25, 'sustain': 0.6, 'release': 0.1,
                       'baseFrequency': 900, 'octaves': 3},
}
_SQUARE_LEAD = {
    'oscillator': {'type': 'fatsquare', 'count': 2, 'spread': 18},
    'filter': {'Q': 1.5, 'type': 'lowpass', 'rolloff': -12},
    'envelope': {'attack': 0.005, 'decay': 0.18, 'sustain': 0.5, 'release': 0.1},
    'filterEnvelope': {'attack': 0.005, 'decay': 0.2, 'sustain': 0.5, 'release': 0.1,
                       'baseFrequency': 1100, 'octaves': 2.5},
}
_LEAD_FX = [_chorus(1.2, 3, 0.4, 0.3), _delay('8n.', 0.35, 0.25), _reverb(2.2, 0.25)]

_LEADS = [
    # Anthem — rises to the fifth, answers from the flat six
    _cfg('lead', 'lead', -13, '8n', 'MonoSynth', _SUPERSAW, _LEAD_FX,
         _at({0: 'A4', 2: 'A4', 4: 'C5', 6: 'E5', 8: 'A4', 10: 'A4', 12: 'D5', 14: 'C5',
              16: 'F5', 18: 'E5', 20: 'C5', 22: 'A4', 24: 'G4', 26: 'A4', 28: 'B4', 30: 'A4'})),
    # Call from the octave, falling home
    _cfg('lead', 'lead', -13, '8n', 'MonoSynth', _SUPERSAW, _LEAD_FX,
         _at({0: 'A5', 3: 'G5', 6: 'E5', 8: 'A4', 11: 'C5', 14: 'D5',
              16: 'E5', 19: 'D5', 22: 'C5', 24: 'A4', 26: 'A4', 28: 'G4', 30: 'A4'})),
    # Galloping riff — two 16ths and an 8th, the rock-guitar feel
    _cfg('lead', 'lead', -14, '16n', 'MonoSynth', _SQUARE_LEAD, _LEAD_FX,
         ['A4', 'A4', 'A4', _N, 'C5', 'C5', 'A4', _N, 'A4', 'A4', 'A4', _N, 'E5', 'D5', 'C5', _N,
          'A4', 'A4', 'A4', _N, 'C5', 'C5', 'A4', _N, 'F5', 'F5', 'E5', _N, 'G5', 'E5', 'A4', _N]),
    # Major lift — the raised third: bright, almost euphoric
    _cfg('lead', 'lead', -13, '8n', 'MonoSynth', _SUPERSAW, _LEAD_FX,
         _at({0: 'A4', 2: 'C#5', 4: 'E5', 6: 'A5', 8: 'A4', 10: 'E5', 12: 'F#5', 14: 'E5',
              16: 'A4', 18: 'C#5', 20: 'E5', 22: 'A5', 24: 'B5', 26: 'A5', 28: 'E5', 30: 'A4'})),
    # Octave pedal under a slow falling line
    _cfg('lead', 'lead', -14, '16n', 'MonoSynth', _SQUARE_LEAD, _LEAD_FX,
         ['A4', _N, 'A5', 'A4', _N, 'A5', 'G5', _N, 'A4', _N, 'A5', 'A4', _N, 'A5', 'E5', _N,
          'A4', _N, 'A5', 'A4', _N, 'A5', 'F5', _N, 'A4', _N, 'E5', 'A4', _N, 'D5', 'C5', 'A4']),
]

# Chord stabs on the offbeats, following the root — the "piano" of full-on.
_STABS = [
    _cfg('stab', 'stab', -19, '16n', 'PolySynth',
         {'oscillator': {'type': 'sawtooth'},
          'envelope': {'attack': 0.003, 'decay': 0.12, 'sustain': 0.1, 'release': 0.1}},
         [_filt('lowpass', 3200, 1), _reverb(1.6, 0.25)],
         _on(range(2, 32, 4), 'A3,C4,E4')),
    _cfg('stab', 'stab', -19, '16n', 'PolySynth',
         {'oscillator': {'type': 'square'},
          'envelope': {'attack': 0.003, 'decay': 0.1, 'sustain': 0.1, 'release': 0.1}},
         [_filt('lowpass', 2600, 1), _delay('8n', 0.25, 0.2)],
         _on([2, 6, 10, 13, 18, 22, 26, 29], 'A3,E4,A4')),
]

_PADS = [
    _cfg('pad', 'pad', -22, '1m', 'PolySynth',
         {'oscillator': {'type': 'sawtooth'},
          'envelope': {'attack': 0.4, 'decay': 0.4, 'sustain': 0.8, 'release': 1.5}},
         [_filt('lowpass', 1800, 1), _chorus(0.6, 3, 0.5, 0.4), _reverb(3.5, 0.5)],
         _on([0, 16], 'A3,C4,E4'),
         automation=[_auto('effect:0:frequency', 1000, 3200, 'ramp')]),
]


class FullOnTrackGenerator(BaseTrackGenerator):
    """Full-on: morning psytrance. The rolling bass of psytrance under a big, bright tune."""
    GENRE = GenreType.FULL_ON
    BPM_RANGE = (140, 146)
    LEVEL_DB = -4.5
    PROFILE = GenreProfile(
        drums='Tight, punchy four-on-the-floor kick; offbeat open hi-hat over 16ths',
        bass='Rolling K-B-B-B that follows the chords, moving every bar',
        signature='Big, bright, singable leads on stacked saws, with chord stabs',
        mood='Happy, uplifting, euphoric',
        key_trait='signature',
        kick_pattern='four',
        bass_pattern='rolling_chords',
    )
    KEY_ROLES = ('lead', 'bass')
    SIDECHAIN_DEPTH = 1.0
    SIDECHAIN_RELEASE = 0.2

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_BASSES))
        open_hat = copy.deepcopy(cls._pick(_OPEN_HATS))
        closed_hat = copy.deepcopy(cls._pick(_CLOSED_HATS))
        lead = copy.deepcopy(cls._pick(_LEADS))

        kick['pattern']['velocities'] = _vel_kick(kick['pattern']['steps'])
        bass['pattern']['velocities'] = _vel_roll(bass['pattern']['steps'], _ROLL_LEVELS, (0.85, 0.9))
        open_hat['pattern']['velocities'] = _vel_flat(open_hat['pattern']['steps'], 0.7, 0.88)
        closed_hat['pattern']['velocities'] = _vel_groove(closed_hat['pattern']['steps'])
        lead['pattern']['velocities'] = _vel(lead['pattern']['steps'], accent_prob=0.25, ghost_prob=0.0)
        layers = [kick, bass, open_hat, closed_hat, lead]

        if random.random() < 0.6:
            stab = copy.deepcopy(cls._pick(_STABS))
            stab['pattern']['velocities'] = _vel_flat(stab['pattern']['steps'], 0.6, 0.8)
            layers.append(stab)
        if random.random() < 0.4:
            layers.append(copy.deepcopy(cls._pick(_PADS)))
        if random.random() < 0.5:
            layers.append(copy.deepcopy(cls._pick(_FILLS)))

        cls._apply_key_coherence(layers)
        return layers
