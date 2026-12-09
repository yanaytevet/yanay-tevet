import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _at, _cfg, _delay, _filt, _on, _phrase, _pingpong, _reverb, _vel, _vel_flat,
    _vel_groove,
)

# ---------------------------------------------------------------------------
# DRUMS — the one drop: nothing on beat 1, kick and rim together on beat 3 of
# each bar (in half-time feel: steps 8 and 24). A steppers variant puts a soft
# kick on every beat. The snare is thrown into a long echo now and then.
# ---------------------------------------------------------------------------
_KICK_PATTERNS = [[8, 24], [8, 24], [8, 22, 24], [0, 8, 16, 24]]
_KICK = _cfg('kick', 'kick', -2, '8n', 'MembraneSynth',
             {'pitchDecay': 0.05, 'octaves': 4,
              'envelope': {'attack': 0.002, 'decay': 0.35, 'sustain': 0, 'release': 0.2}},
             [_filt('lowpass', 1500, 0.7)], _on(_KICK_PATTERNS[0], 'A1'))
_RIM = _cfg('snare', 'snare', -12, '16n', 'MembraneSynth',
            {'pitchDecay': 0.004, 'octaves': 1.8,
             'envelope': {'attack': 0.001, 'decay': 0.07, 'sustain': 0, 'release': 0.03}},
            [_reverb(2.0, 0.3)], _on([8, 24], 'E5'))
# The dub snare: one hit per loop feeding a long, dark echo.
_ECHO_SNARE = _cfg('echo_snare', 'snare', -13, '8n', 'NoiseSynth',
                   {'noise': {'type': 'pink'},
                    'envelope': {'attack': 0.001, 'decay': 0.14, 'sustain': 0, 'release': 0.06}},
                   [_filt('bandpass', 1600, 1.5), _delay('8n.', 0.65, 0.6), _reverb(3.0, 0.4)],
                   _on([30], 'C4'))
_HAT = _cfg('hihat', 'hihat', -22, '16n', 'NoiseSynth',
            {'noise': {'type': 'white'},
             'envelope': {'attack': 0.001, 'decay': 0.03, 'sustain': 0, 'release': 0.01}},
            [_filt('highpass', 7000, 1)], _on([2, 6, 7, 10, 14, 18, 22, 23, 26, 30], 'C4'), pan=0.3)

# Deep reggae bass: round, heavy, melodic, with silence between phrases.
_SUB = {
    'oscillator': {'type': 'sine'}, 'filter': {'Q': 1, 'type': 'lowpass', 'rolloff': -24},
    'envelope': {'attack': 0.005, 'decay': 0.3, 'sustain': 0.7, 'release': 0.12},
    'filterEnvelope': {'attack': 0.005, 'decay': 0.2, 'sustain': 0.6, 'release': 0.1,
                       'baseFrequency': 220, 'octaves': 1.5},
}
_BASSES = [
    _cfg('bass', 'bass', -4, '8n', 'MonoSynth', _SUB, [],
         _at({0: 'A1', 3: 'A1', 6: 'C2', 8: 'D2', 11: 'C2', 16: 'A1', 19: 'A1', 22: 'G1', 24: 'E1', 27: 'G1'})),
    _cfg('bass', 'bass', -4, '8n', 'MonoSynth', _SUB, [],
         _at({0: 'A1', 2: 'A1', 4: 'E2', 6: 'D2', 8: 'C2', 16: 'A1', 18: 'A1', 20: 'C2', 22: 'D2', 24: 'A1'})),
    _cfg('bass', 'bass', -4, '8n', 'MonoSynth', _SUB, [],
         _at({0: 'A1', 6: 'A1', 7: 'C2', 8: 'A1', 14: 'G1', 16: 'A1', 22: 'A1', 23: 'D2', 24: 'C2', 28: 'A1'})),
]

# The skank: a short minor chord on every offbeat, echoing.
_SKANKS = [
    _cfg('stab', 'stab', -10, '16n', 'PolySynth',
         {'oscillator': {'type': 'triangle'},
          'envelope': {'attack': 0.003, 'decay': 0.1, 'sustain': 0.05, 'release': 0.08}},
         [_filt('bandpass', 1200, 1), _pingpong('8n.', 0.5, 0.4), _reverb(2.5, 0.3)],
         _on([4, 12, 20, 28], 'A3,C4,E4')),
    _cfg('stab', 'stab', -10, '16n', 'PolySynth',
         {'oscillator': {'type': 'square'},
          'envelope': {'attack': 0.003, 'decay': 0.09, 'sustain': 0.05, 'release': 0.08}},
         [_filt('lowpass', 1600, 1), _delay('8n.', 0.6, 0.45), _reverb(2.5, 0.3)],
         _at({4: 'A3,C4,E4', 12: 'A3,C4,E4', 20: 'A3,D4,F4', 28: 'A3,C4,E4'})),
]
# The organ bubble: a soft double tap on the off-8ths between the skanks, the shuffle that makes it
# reggae rather than just slow.
_BUBBLE = _cfg('bubble', 'pad', -19, '16n', 'PolySynth',
               {'oscillator': {'type': 'sine'},
                'envelope': {'attack': 0.005, 'decay': 0.08, 'sustain': 0.2, 'release': 0.06}},
               [_filt('lowpass', 1200, 1), _reverb(1.5, 0.2)],
               _on([2, 3, 6, 10, 11, 14, 18, 19, 22, 26, 27, 30], 'A3,E4'))
_MELODICAS = [
    _cfg('lead', 'lead', -17, '4n', 'Synth',
         {'oscillator': {'type': 'square'},
          'envelope': {'attack': 0.04, 'decay': 0.2, 'sustain': 0.6, 'release': 0.3}},
         [_filt('lowpass', 1800, 1), _delay('4n.', 0.55, 0.45), _reverb(3.0, 0.4)],
         _phrase(32, (2, 'A4'), (6, 'C5 - E5'), (18, 'A4'), (22, 'G4 - A4'))),
]


class DubTrackGenerator(BaseTrackGenerator):
    """Dub: reggae stripped to drum and bass, with echo as the lead instrument."""
    GENRE = GenreType.DUB
    BPM_RANGE = (65, 90)
    LEVEL_DB = -4.6
    PROFILE = GenreProfile(
        drums='One drop: kick and rim together on beat 3, nothing on 1; a snare flung into echo',
        bass='Deep, round reggae bass playing a melodic line with silences',
        signature='Short offbeat chords (the skank) repeating away in echo',
        mood='Heavy, spacious, laid-back',
        key_trait='bass',
        kick_pattern='one_drop',
        bass_pattern='reggae',
    )
    KEY_ROLES = ('bass', 'stab')
    SIDECHAIN_DEPTH = 0.2
    SIDECHAIN_RELEASE = 0.5

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(_KICK)
        kick['pattern']['steps'] = _on(random.choice(_KICK_PATTERNS), 'A1')
        hat = copy.deepcopy(_HAT)
        hat['pattern']['velocities'] = _vel_groove(hat['pattern']['steps'])
        skank = copy.deepcopy(cls._pick(_SKANKS))
        skank['pattern']['velocities'] = _vel_flat(skank['pattern']['steps'], 0.7, 0.85)
        bubble = copy.deepcopy(_BUBBLE)
        bubble['pattern']['velocities'] = _vel_groove(bubble['pattern']['steps'])
        layers = [kick, copy.deepcopy(_RIM), hat, copy.deepcopy(cls._pick(_BASSES)), skank, bubble]
        if random.random() < 0.7:
            layers.append(copy.deepcopy(_ECHO_SNARE))
        if random.random() < 0.5:
            lead = copy.deepcopy(cls._pick(_MELODICAS))
            lead['pattern']['velocities'] = _vel(lead['pattern']['steps'], accent_prob=0.2, ghost_prob=0.0)
            layers.append(lead)
        cls._apply_key_coherence(layers)
        return layers
