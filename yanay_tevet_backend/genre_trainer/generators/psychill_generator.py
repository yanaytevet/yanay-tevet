import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _at, _auto, _cfg, _chorus, _delay, _filt, _on, _phrase, _pingpong,
    _reverb, _slides, _vel, _vel_groove,
)

# ---------------------------------------------------------------------------
# DRUMS — slow and soft, never four-on-the-floor: a kick on 1 and a pushed one
# before 3, a rim or soft snare on the backbeat, a shaker. Everything has room.
# ---------------------------------------------------------------------------
_KICK_PATTERNS = [[0, 10, 16, 26], [0, 7, 16, 22], [0, 10, 16, 23, 26]]
_KICK = _cfg('kick', 'kick', -3, '8n', 'MembraneSynth',
             {'pitchDecay': 0.05, 'octaves': 5,
              'envelope': {'attack': 0.002, 'decay': 0.4, 'sustain': 0, 'release': 0.2}},
             [_filt('lowpass', 1800, 0.7)], _on(_KICK_PATTERNS[0], 'A1'))
_SNARES = [
    _cfg('snare', 'snare', -14, '8n', 'NoiseSynth',
         {'noise': {'type': 'pink'}, 'envelope': {'attack': 0.002, 'decay': 0.16, 'sustain': 0, 'release': 0.08}},
         [_filt('bandpass', 1800, 1), _reverb(2.5, 0.4)], _on([8, 24], 'C4')),
    _cfg('snare', 'snare', -15, '16n', 'MembraneSynth',
         {'pitchDecay': 0.005, 'octaves': 2,
          'envelope': {'attack': 0.001, 'decay': 0.07, 'sustain': 0, 'release': 0.03}},
         [_delay('8n.', 0.4, 0.3), _reverb(2.0, 0.3)], _on([8, 24, 29], 'E4')),
]
_SHAKER = _cfg('shaker', 'hihat', -24, '16n', 'NoiseSynth',
               {'noise': {'type': 'white'},
                'envelope': {'attack': 0.008, 'decay': 0.05, 'sustain': 0, 'release': 0.02}},
               [_filt('bandpass', 6500, 1.2)], _on(range(0, 32, 2), 'C4'), pan=0.3)

# Deep, held sub notes — two or three per bar.
_BASSES = [
    _cfg('bass', 'bass', -8, '4n', 'MonoSynth',
         {'oscillator': {'type': 'triangle'}, 'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -24},
          'envelope': {'attack': 0.01, 'decay': 0.3, 'sustain': 0.8, 'release': 0.2},
          'filterEnvelope': {'attack': 0.01, 'decay': 0.2, 'sustain': 0.5, 'release': 0.2,
                             'baseFrequency': 120, 'octaves': 2}},
         [], _at({0: 'A1', 6: 'A1', 10: 'C2', 16: 'A1', 22: 'G1', 26: 'A1'})),
    _cfg('bass', 'bass', -8, '4n', 'MonoSynth',
         {'oscillator': {'type': 'sine'}, 'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -24},
          'envelope': {'attack': 0.01, 'decay': 0.3, 'sustain': 0.9, 'release': 0.25},
          'filterEnvelope': {'attack': 0.01, 'decay': 0.2, 'sustain': 0.8, 'release': 0.2,
                             'baseFrequency': 200, 'octaves': 1.5}},
         [], _at({0: 'A1', 10: 'A1', 14: 'E2', 16: 'A1', 26: 'A1', 30: 'G1'})),
]

# ---------------------------------------------------------------------------
# PSY SOUNDS — what makes it psychill rather than plain downtempo: a slow acid
# squelch with slides, and liquid FM drops, both swimming in delay.
# ---------------------------------------------------------------------------
_ACID = {
    'oscillator': {'type': 'sawtooth'},
    'filter': {'Q': 12, 'type': 'lowpass', 'rolloff': -24},
    'envelope': {'attack': 0.005, 'decay': 0.25, 'sustain': 0.3, 'release': 0.15},
    'filterEnvelope': {'attack': 0.005, 'decay': 0.22, 'sustain': 0.2, 'release': 0.15,
                       'baseFrequency': 250, 'octaves': 3.5},
}
_SQUELCHES = [
    _cfg('lead', 'lead', -16, '8n', 'MonoSynth', _ACID,
         [_filt('lowpass', 1500, 2), _pingpong('8n.', 0.5, 0.4), _reverb(3.0, 0.35)],
         _at({0: 'A3', 3: 'A3', 6: 'C4', 8: 'A3', 12: 'E4', 14: 'D4', 16: 'A3', 19: 'A3', 22: 'G3', 24: 'A3',
              28: 'Bb3', 30: 'A3'}),
         automation=[_auto('effect:0:frequency', 500, 4000, 'tri')]),
    _cfg('lead', 'lead', -16, '8n', 'MonoSynth', _ACID,
         [_filt('lowpass', 1800, 2), _delay('4n.', 0.45, 0.4), _reverb(3.5, 0.4)],
         _at({2: 'A3', 4: 'A4', 6: 'A3', 10: 'E4', 12: 'A3', 18: 'A3', 20: 'A4', 22: 'G4', 24: 'E4', 26: 'A3'}),
         automation=[_auto('effect:0:frequency', 600, 3500, 'ramp')]),
]
_DROPS = [
    _cfg('drops', 'perc', -19, '16n', 'FMSynth',
         {'harmonicity': 2, 'modulationIndex': 8,
          'envelope': {'attack': 0.001, 'decay': 0.12, 'sustain': 0, 'release': 0.05},
          'modulationEnvelope': {'attack': 0.001, 'decay': 0.05, 'sustain': 0, 'release': 0.03}},
         [_pingpong('8n.', 0.55, 0.5), _reverb(3.0, 0.4)],
         _phrase(32, (5, 'A5'), (11, 'E6 A5'), (21, 'A5'), (27, 'C6')), pan=-0.3),
]
_PADS = [
    _cfg('pad', 'pad', -18, '2m', 'PolySynth',
         {'oscillator': {'type': 'sawtooth'},
          'envelope': {'attack': 1.2, 'decay': 0.5, 'sustain': 0.9, 'release': 3.0}},
         [_filt('lowpass', 1400, 1), _chorus(0.3, 4, 0.6, 0.5), _reverb(6.0, 0.6)],
         _on([0], 'A3,E4,G4,C5'), automation=[_auto('effect:0:frequency', 700, 2400, 'tri')]),
    _cfg('pad', 'pad', -18, '1m', 'PolySynth',
         {'oscillator': {'type': 'triangle'},
          'envelope': {'attack': 1.0, 'decay': 0.5, 'sustain': 0.9, 'release': 3.0}},
         [_chorus(0.4, 4, 0.6, 0.5), _reverb(6.0, 0.65)],
         _at({0: 'A3,C4,E4,B4', 16: 'A3,D4,F4,A4'})),
]


class PsychillTrackGenerator(BaseTrackGenerator):
    """Psychill: slow and floating, but with psytrance's sounds — squelches, cosmic pads, acid."""
    GENRE = GenreType.PSYCHILL
    BPM_RANGE = (80, 110)
    LEVEL_DB = -3.6
    PROFILE = GenreProfile(
        drums='Slow, soft broken beat: a deep kick, a distant snare on the backbeat',
        bass='Deep, held sub notes with lots of room',
        signature='Slow acid squelches and liquid drops swimming in delay over cosmic pads',
        mood='Floating, spacey, psychedelic',
        key_trait='signature',
        kick_pattern='slow_broken',
        bass_pattern='held_sub',
    )
    KEY_ROLES = ('lead', 'pad')
    SIDECHAIN_DEPTH = 0.4
    SIDECHAIN_RELEASE = 0.5

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(_KICK)
        kick['pattern']['steps'] = _on(random.choice(_KICK_PATTERNS), 'A1')
        snare = copy.deepcopy(cls._pick(_SNARES))
        bass = copy.deepcopy(cls._pick(_BASSES))
        squelch = copy.deepcopy(cls._pick(_SQUELCHES))
        squelch['pattern']['velocities'] = _vel(squelch['pattern']['steps'], accent_prob=0.25, ghost_prob=0.0)
        squelch['pattern']['slides'] = _slides(squelch['pattern']['steps'], 0.5)
        layers = [kick, snare, bass, squelch, copy.deepcopy(cls._pick(_PADS))]
        if random.random() < 0.7:
            shaker = copy.deepcopy(_SHAKER)
            shaker['pattern']['velocities'] = _vel_groove(shaker['pattern']['steps'])
            layers.append(shaker)
        if random.random() < 0.6:
            layers.append(copy.deepcopy(cls._pick(_DROPS)))
        cls._apply_key_coherence(layers)
        return layers
