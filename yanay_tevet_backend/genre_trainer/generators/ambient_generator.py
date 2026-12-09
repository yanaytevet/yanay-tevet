import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _at, _auto, _cfg, _chorus, _delay, _filt, _on, _pingpong, _reverb, _vel,
)

# ---------------------------------------------------------------------------
# No drums at all. Two slow pads a fifth or an octave apart, a drone under
# them, a wash of filtered noise, and now and then a bell far away in reverb.
# Every attack is slow, so nothing marks a beat.
# ---------------------------------------------------------------------------
_PADS = [
    _cfg('pad', 'pad', -14, '2m', 'PolySynth',
         {'oscillator': {'type': 'sawtooth'},
          'envelope': {'attack': 2.5, 'decay': 1.0, 'sustain': 0.9, 'release': 4.0}},
         [_filt('lowpass', 1200, 1), _chorus(0.2, 5, 0.7, 0.6), _reverb(8.0, 0.7)],
         _on([0], 'A3,E4,B4,C#5'), automation=[_auto('effect:0:frequency', 500, 2200, 'tri')]),
    _cfg('pad', 'pad', -14, '2m', 'PolySynth',
         {'oscillator': {'type': 'triangle'},
          'envelope': {'attack': 3.0, 'decay': 1.0, 'sustain': 0.9, 'release': 4.0}},
         [_chorus(0.15, 6, 0.7, 0.6), _reverb(9.0, 0.75)],
         _on([0], 'A3,D4,E4,A4')),
    _cfg('pad', 'pad', -15, '1m', 'PolySynth',
         {'oscillator': {'type': 'sine'},
          'envelope': {'attack': 2.0, 'decay': 1.0, 'sustain': 0.9, 'release': 4.0}},
         [_chorus(0.25, 5, 0.6, 0.5), _reverb(8.0, 0.7)],
         _at({0: 'A3,E4,G4', 16: 'A3,D4,F#4'})),
]
_DRONES = [
    _cfg('drone', 'sub', -16, '2m', 'AMSynth',
         {'harmonicity': 0.5,
          'envelope': {'attack': 3.0, 'decay': 1.0, 'sustain': 1.0, 'release': 4.0},
          'modulationEnvelope': {'attack': 4.0, 'decay': 1.0, 'sustain': 1.0, 'release': 4.0}},
         [_filt('lowpass', 400, 1), _reverb(6.0, 0.5)], _on([0], 'A2')),
]
_WASHES = [
    _cfg('wash', 'perc', -26, '2m', 'NoiseSynth',
         {'noise': {'type': 'pink'}, 'envelope': {'attack': 3.0, 'decay': 1.0, 'sustain': 0.8, 'release': 3.0}},
         [_filt('bandpass', 1500, 2), _reverb(6.0, 0.6)], _on([0], 'C4'),
         automation=[_auto('effect:0:frequency', 600, 3500, 'tri')]),
]
_BELLS = [
    _cfg('bell', 'lead', -20, '2n', 'FMSynth',
         {'harmonicity': 3.5, 'modulationIndex': 6,
          'envelope': {'attack': 0.01, 'decay': 2.0, 'sustain': 0, 'release': 2.0},
          'modulationEnvelope': {'attack': 0.01, 'decay': 0.6, 'sustain': 0, 'release': 1.0}},
         [_pingpong('4n.', 0.5, 0.5), _reverb(9.0, 0.7)],
         _at({5: 'A5', 19: 'E5', 27: 'A5'})),
    _cfg('bell', 'lead', -21, '2n', 'Synth',
         {'oscillator': {'type': 'sine'},
          'envelope': {'attack': 0.3, 'decay': 1.5, 'sustain': 0.2, 'release': 2.5}},
         [_delay('2n', 0.5, 0.5), _reverb(9.0, 0.7)],
         _at({3: 'A4', 13: 'B4', 22: 'A4'})),
]


class AmbientTrackGenerator(BaseTrackGenerator):
    """Ambient: no steady beat at all — pads and textures that drift."""
    GENRE = GenreType.AMBIENT
    BPM_RANGE = (60, 90)
    LEVEL_DB = 0.0
    PROFILE = GenreProfile(
        drums='None: no kick, no beat to tap along to',
        bass='A low drone that never moves',
        signature='Long pads and textures that swell and drift, a far-away bell',
        mood='Still, weightless, calm',
        key_trait='drums',
        kick_pattern='none',
        bass_pattern='drone',
    )
    KEY_ROLES = ('pad',)
    SIDECHAIN_DEPTH = 0.0
    SIDECHAIN_RELEASE = 0.5

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        layers = [copy.deepcopy(pad) for pad in random.sample(_PADS, 2)]
        layers.append(copy.deepcopy(cls._pick(_DRONES)))
        if random.random() < 0.7:
            layers.append(copy.deepcopy(cls._pick(_WASHES)))
        if random.random() < 0.7:
            bell = copy.deepcopy(cls._pick(_BELLS))
            bell['pattern']['velocities'] = _vel(bell['pattern']['steps'], accent_prob=0.1, ghost_prob=0.2)
            layers.append(bell)
        cls._apply_key_coherence(layers)
        return layers
