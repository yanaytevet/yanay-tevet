import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _at, _cfg, _chorus, _delay, _filt, _on, _reverb, _vel, _vel_groove,
    _vel_snare,
)

# ---------------------------------------------------------------------------
# DRUMS — a laid-back groove played by hand: kick on 1 and the "and" of 2, a
# rim on 2 and 4, and hand drums (pitched membranes) talking around them.
# ---------------------------------------------------------------------------
_KICK_PATTERNS = [[0, 6, 16, 22], [0, 6, 16, 19, 22], [0, 10, 16, 22]]
_KICK = _cfg('kick', 'kick', -3, '8n', 'MembraneSynth',
             {'pitchDecay': 0.04, 'octaves': 4,
              'envelope': {'attack': 0.002, 'decay': 0.3, 'sustain': 0, 'release': 0.15}},
             [_filt('lowpass', 2200, 0.7)], _on(_KICK_PATTERNS[0], 'A1'))
_RIM = _cfg('snare', 'snare', -15, '16n', 'MembraneSynth',
            {'pitchDecay': 0.004, 'octaves': 1.6,
             'envelope': {'attack': 0.001, 'decay': 0.06, 'sustain': 0, 'release': 0.03}},
            [_reverb(1.5, 0.25)], _on([4, 12, 20, 28], 'E5'))
_SHAKER = _cfg('shaker', 'hihat', -22, '16n', 'NoiseSynth',
               {'noise': {'type': 'white'},
                'envelope': {'attack': 0.01, 'decay': 0.05, 'sustain': 0, 'release': 0.02}},
               [_filt('bandpass', 5500, 1.2)], _on(range(32), 'C4'), pan=0.3)
# Hand drums: a low and a high membrane, like a tabla or a pair of congas.
_HAND_DRUMS = [
    _cfg('hand_drums', 'perc', -13, '16n', 'MembraneSynth',
         {'pitchDecay': 0.02, 'octaves': 1.5,
          'envelope': {'attack': 0.001, 'decay': 0.16, 'sustain': 0, 'release': 0.06}},
         [_reverb(1.2, 0.2)],
         _at({2: 'D3', 3: 'D3', 7: 'A3', 10: 'D3', 13: 'A3', 14: 'A3', 18: 'D3', 19: 'D3', 23: 'A3', 26: 'D3',
              29: 'A3', 30: 'G3', 31: 'A3'}), pan=-0.25),
    _cfg('hand_drums', 'perc', -13, '16n', 'MembraneSynth',
         {'pitchDecay': 0.03, 'octaves': 2,
          'envelope': {'attack': 0.001, 'decay': 0.2, 'sustain': 0, 'release': 0.08}},
         [_reverb(1.2, 0.2)],
         _at({3: 'E3', 6: 'B3', 9: 'E3', 11: 'B3', 14: 'E3', 19: 'E3', 22: 'B3', 25: 'E3', 27: 'B3', 28: 'B3',
              30: 'E3'}), pan=-0.25),
]

# Warm, round bass playing a simple line with rests.
_BASSES = [
    _cfg('bass', 'bass', -7, '8n', 'MonoSynth',
         {'oscillator': {'type': 'triangle'}, 'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -24},
          'envelope': {'attack': 0.005, 'decay': 0.25, 'sustain': 0.4, 'release': 0.15},
          'filterEnvelope': {'attack': 0.005, 'decay': 0.2, 'sustain': 0.4, 'release': 0.15,
                             'baseFrequency': 180, 'octaves': 2.2}},
         [], _at({0: 'A1', 6: 'A1', 8: 'C2', 12: 'D2', 16: 'A1', 22: 'A1', 24: 'G1', 28: 'E1'})),
    _cfg('bass', 'bass', -7, '8n', 'MonoSynth',
         {'oscillator': {'type': 'sine'}, 'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -24},
          'envelope': {'attack': 0.005, 'decay': 0.3, 'sustain': 0.5, 'release': 0.15},
          'filterEnvelope': {'attack': 0.005, 'decay': 0.2, 'sustain': 0.6, 'release': 0.15,
                             'baseFrequency': 250, 'octaves': 1.5}},
         [], _at({0: 'A1', 3: 'A1', 6: 'E2', 10: 'A1', 16: 'A1', 19: 'A1', 22: 'D2', 26: 'C2', 30: 'A1'})),
]

# ---------------------------------------------------------------------------
# MELODY — the organic, "world" voice: a plucked string (sitar or oud) or a
# flute, phrasing loosely in an Eastern scale (A, Bb, C#, D, E, F, G).
# ---------------------------------------------------------------------------
_PLUCK = {
    'harmonicity': 3, 'modulationIndex': 9,
    'envelope': {'attack': 0.001, 'decay': 0.5, 'sustain': 0, 'release': 0.3},
    'modulationEnvelope': {'attack': 0.001, 'decay': 0.15, 'sustain': 0, 'release': 0.1},
}
_FLUTE = {
    'oscillator': {'type': 'sine'},
    'envelope': {'attack': 0.08, 'decay': 0.2, 'sustain': 0.8, 'release': 0.4},
}
_MELODIES = [
    _cfg('lead', 'lead', -13, '8n', 'FMSynth', _PLUCK, [_delay('8n.', 0.3, 0.25), _reverb(2.5, 0.3)],
         _at({0: 'A3', 2: 'A3', 3: 'Bb3', 4: 'C#4', 6: 'D4', 8: 'E4', 11: 'D4', 12: 'C#4', 14: 'Bb3',
              16: 'A3', 18: 'A3', 20: 'E4', 22: 'F4', 23: 'E4', 24: 'D4', 26: 'C#4', 28: 'Bb3', 30: 'A3'})),
    _cfg('lead', 'lead', -14, '4n', 'Synth', _FLUTE, [_chorus(2.5, 2, 0.3, 0.3), _reverb(3.5, 0.45)],
         _at({0: 'A4', 6: 'C#5', 8: 'D5', 12: 'E5', 16: 'A4', 20: 'G4', 22: 'F4', 24: 'E4', 28: 'A4'})),
    _cfg('lead', 'lead', -13, '8n', 'FMSynth', _PLUCK, [_delay('4n', 0.3, 0.25), _reverb(2.5, 0.3)],
         _at({0: 'A3', 1: 'A3', 4: 'E4', 6: 'D4', 7: 'C#4', 8: 'A3', 12: 'A4', 14: 'G4', 16: 'A3', 17: 'A3',
              20: 'F4', 22: 'E4', 24: 'D4', 25: 'C#4', 26: 'Bb3', 28: 'A3'})),
]
_PAD = _cfg('pad', 'pad', -20, '2m', 'PolySynth',
            {'oscillator': {'type': 'triangle'},
             'envelope': {'attack': 1.0, 'decay': 0.5, 'sustain': 0.9, 'release': 2.5}},
            [_chorus(0.4, 4, 0.5, 0.4), _reverb(5.0, 0.55)], _on([0], 'A3,E4,A4'))


class DowntempoTrackGenerator(BaseTrackGenerator):
    """Downtempo: a laid-back groove with organic, world-music sounds."""
    GENRE = GenreType.DOWNTEMPO
    BPM_RANGE = (85, 115)
    LEVEL_DB = -0.3
    PROFILE = GenreProfile(
        drums='Laid-back groove played by hand: soft kick, rim on 2 and 4, hand drums',
        bass='Warm, round bass playing a simple line with rests',
        signature='An organic lead (plucked string or flute) in an Eastern scale',
        mood='Laid-back, warm, earthy',
        key_trait='signature',
        kick_pattern='laid_back',
        bass_pattern='melodic',
    )
    KEY_ROLES = ('lead', 'perc')
    SIDECHAIN_DEPTH = 0.3
    SIDECHAIN_RELEASE = 0.5

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(_KICK)
        kick['pattern']['steps'] = _on(random.choice(_KICK_PATTERNS), 'A1')
        rim = copy.deepcopy(_RIM)
        rim['pattern']['velocities'] = _vel_snare(rim['pattern']['steps'])
        drums = copy.deepcopy(cls._pick(_HAND_DRUMS))
        drums['pattern']['velocities'] = _vel(drums['pattern']['steps'], accent_prob=0.3, ghost_prob=0.25)
        shaker = copy.deepcopy(_SHAKER)
        shaker['pattern']['velocities'] = _vel_groove(shaker['pattern']['steps'])
        melody = copy.deepcopy(cls._pick(_MELODIES))
        melody['pattern']['velocities'] = _vel(melody['pattern']['steps'], accent_prob=0.25, ghost_prob=0.1)
        layers = [kick, rim, drums, shaker, copy.deepcopy(cls._pick(_BASSES)), melody]
        if random.random() < 0.6:
            layers.append(copy.deepcopy(_PAD))
        cls._apply_key_coherence(layers)
        return layers
