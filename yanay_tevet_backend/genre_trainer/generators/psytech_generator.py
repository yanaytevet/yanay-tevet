import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _GATE, _N, _auto, _cfg, _dist, _filt, _psy_bass, _reverb, _rolling, _vel,
    _vel_flat, _vel_groove, _vel_kick, _vel_snare,
)
from genre_trainer.generators.techno_generator import _CLAPS, _HIHATS, _OPEN_HATS, _PERCS, _STABS

_STEPS = 32

# ---------------------------------------------------------------------------
# KICKS — a techno kick, not a psy one: long, low and driven, with weight that
# rings on past the first bass 16th. Under a rolling bass this is the tell.
# ---------------------------------------------------------------------------
_KICKS = [
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.05, 'octaves': 8,
          'envelope': {'attack': 0.001, 'decay': 0.4, 'sustain': 0.01, 'release': 0.4}},
         [_dist(0.35, 0.4)], ['E1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.045, 'octaves': 8.5,
          'envelope': {'attack': 0.001, 'decay': 0.36, 'sustain': 0.01, 'release': 0.4}},
         [_dist(0.5, 0.45), _filt('lowpass', 5000, 0.7)], ['F1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.06, 'octaves': 7,
          'envelope': {'attack': 0.001, 'decay': 0.44, 'sustain': 0.01, 'release': 0.5}},
         [_dist(0.3, 0.35), _reverb(1.0, 0.1)], ['E1', _N, _N, _N] * 8),
]

# ---------------------------------------------------------------------------
# BASSES — the psy roll (gated, K-B-B-B) kept dark and plain: one note, a low
# filter, a slow sweep. Techno's patience on psy's bassline. Written on A1.
# ---------------------------------------------------------------------------
_DARK = _psy_bass(80, 4.0, 0.06, hold=0.22, q=3)
_DRIVE = _psy_bass(95, 4.3, 0.05, hold=0.28, q=4)

_BASSES = [
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DARK, [_dist(0.25, 0.3), _filt('lowpass', 1200, 2)],
         _rolling('A1'), automation=[_auto('effect:1:frequency', 500, 2200, 'tri')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DRIVE, [_dist(0.35, 0.35), _filt('lowpass', 1400, 2)],
         _rolling('A1', {15: 'A2', 31: 'A2'}), automation=[_auto('effect:1:frequency', 450, 2600, 'ramp')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DARK, [_dist(0.3, 0.3), _filt('lowpass', 1300, 2)],
         _rolling('A1', {29: 'Bb1', 30: 'Bb1', 31: 'Bb1'}),
         automation=[_auto('effect:1:frequency', 500, 2400, 'tri')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DRIVE, [_dist(0.3, 0.35), _filt('lowpass', 1500, 2)],
         _rolling('A1', {13: 'G1', 14: 'G1', 15: 'G1'}),
         automation=[_auto('effect:1:frequency', 400, 2000, 'tri')]),
]


class PsytechTrackGenerator(BaseTrackGenerator):
    """Psytech: a techno kick and techno's hypnotic loops over a rolling psy bass. Darker and more
    driving than progressive."""
    GENRE = GenreType.PSYTECH
    BPM_RANGE = (130, 142)
    LEVEL_DB = -7.1
    PROFILE = GenreProfile(
        drums='Long, hard, distorted techno kick; loud offbeat open hat, clap on 2 and 4',
        bass='Rolling K-B-B-B on one dark note, straight after every kick',
        signature='Hypnotic one-note techno stabs and metallic loops over the psy bass',
        mood='Dark, driving, hypnotic',
        key_trait='drums',
        kick_pattern='four',
        bass_pattern='rolling',
    )
    KEY_ROLES = ('kick', 'bass')
    SIDECHAIN_DEPTH = 0.9
    SIDECHAIN_RELEASE = 0.3

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_BASSES))
        hihat = copy.deepcopy(cls._pick(_HIHATS))
        open_hat = copy.deepcopy(cls._pick(_OPEN_HATS))

        kick['pattern']['velocities'] = _vel_kick(kick['pattern']['steps'])
        bass['pattern']['velocities'] = _vel_flat(bass['pattern']['steps'], 0.84, 0.94)
        hihat['pattern']['velocities'] = _vel_groove(hihat['pattern']['steps'])
        open_hat['pattern']['velocities'] = _vel(open_hat['pattern']['steps'], accent_prob=0.3, ghost_prob=0.0)
        layers = [kick, bass, hihat, open_hat]

        if random.random() < 0.5:
            clap = copy.deepcopy(cls._pick(_CLAPS))
            clap['pattern']['velocities'] = _vel_snare(clap['pattern']['steps'])
            layers.append(clap)
        if random.random() < 0.6:
            perc = copy.deepcopy(cls._pick(_PERCS))
            perc['pattern']['velocities'] = _vel(perc['pattern']['steps'], accent_prob=0.25, ghost_prob=0.1)
            layers.append(perc)
        if random.random() < 0.75:
            stab = copy.deepcopy(cls._pick(_STABS))
            stab['pattern']['velocities'] = _vel(stab['pattern']['steps'], accent_prob=0.25, ghost_prob=0.0)
            layers.append(stab)

        cls._apply_key_coherence(layers)
        return layers
