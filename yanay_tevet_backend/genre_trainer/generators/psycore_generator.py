import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _GATE, _N, _auto, _cfg, _dist, _filt, _phrase, _pingpong, _psy_bass, _reverb,
    _roll, _slides, _vel, _vel_flat, _vel_groove, _vel_kick,
)
from genre_trainer.generators.hightek_generator import _HIHATS, _OPEN_HATS

# ---------------------------------------------------------------------------
# KICKS — hi-tech's short kick made dirty: heavy drive, the fizz rolled off.
# ---------------------------------------------------------------------------
_KICKS = [
    _cfg('kick', 'kick', 0, '16n', 'MembraneSynth',
         {'pitchDecay': 0.016, 'octaves': 7.5,
          'envelope': {'attack': 0.001, 'decay': 0.19, 'sustain': 0, 'release': 0.03}},
         [_dist(0.6, 0.55), _filt('lowpass', 5000, 0.7)], ['G1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '16n', 'MembraneSynth',
         {'pitchDecay': 0.014, 'octaves': 8,
          'envelope': {'attack': 0.001, 'decay': 0.18, 'sustain': 0, 'release': 0.03}},
         [_dist(0.85, 0.6), _filt('lowpass', 4000, 0.7)], ['A1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '16n', 'MembraneSynth',
         {'pitchDecay': 0.02, 'octaves': 7,
          'envelope': {'attack': 0.001, 'decay': 0.2, 'sustain': 0, 'release': 0.03}},
         [_dist(0.6, 0.5)], ['F#1', _N, _N, _N] * 8),
]

# ---------------------------------------------------------------------------
# BASSES — the gated roll through heavy distortion, crawling in semitones and
# tritones. Written on A1.
# ---------------------------------------------------------------------------
_GRIND = _psy_bass(190, 4.5, 0.04, hold=0.55, q=3)
_RASP = _psy_bass(210, 4.4, 0.045, hold=0.6, q=4)

_BASSES = [
    _cfg('bass', 'bass', -5, _GATE, 'MonoSynth', _GRIND, [_dist(0.45, 0.45)],
         _roll('A1 A1 A1', 'A1 A1 Bb1', 'A1 A1 A1', 'A1 Eb2 A1',
               'A1 A1 A1', 'A1 A1 Bb1', 'A1 A1 A1', 'Bb1 A1 G#1')),
    _cfg('bass', 'bass', -5, _GATE, 'MonoSynth', _RASP, [_dist(0.5, 0.5)],
         _roll('A1 A1 A1', 'A1 A1 A1', 'Bb1 Bb1 Bb1', 'A1 A1 A1',
               'A1 A1 A1', 'A1 A1 A1', 'Eb2 Eb2 Eb2', 'D2 Bb1 A1')),
    _cfg('bass', 'bass', -5, _GATE, 'MonoSynth', _GRIND, [_dist(0.45, 0.45)],
         _roll('A1 A2 A1', 'A1 A1 A1', 'A1 A2 A1', 'A1 Bb1 A1',
               'A1 A2 A1', 'A1 A1 A1', 'A1 A2 A1', 'G#1 A1 Bb1')),
]

# ---------------------------------------------------------------------------
# CHAOS — the top of psycore: screams (a resonant saw sliding through wide
# intervals under distortion), shredded FM noise and voice-like yelps, all in
# 32nds. Dissonant on purpose: tritones and semitones against the root.
# ---------------------------------------------------------------------------
_SCREAM = {
    'oscillator': {'type': 'sawtooth'},
    'filter': {'Q': 12, 'type': 'bandpass', 'rolloff': -24},
    'envelope': {'attack': 0.005, 'decay': 0.1, 'sustain': 0.7, 'release': 0.05},
    'filterEnvelope': {'attack': 0.02, 'decay': 0.15, 'sustain': 0.5, 'release': 0.05,
                       'baseFrequency': 700, 'octaves': 2.5},
}
_SHRED = {
    'harmonicity': 1.41, 'modulationIndex': 70,
    'envelope': {'attack': 0.001, 'decay': 0.04, 'sustain': 0.2, 'release': 0.02},
    'modulationEnvelope': {'attack': 0.001, 'decay': 0.03, 'sustain': 0.5, 'release': 0.02},
}

_CHAOS = [
    # Scream — long slides up a tritone and back
    _cfg('scream', 'lead', -15, '16n', 'MonoSynth', _SCREAM,
         [_dist(0.8, 0.6), _reverb(1.5, 0.25)],
         _phrase(32, (0, 'A4 A4 Eb5 A5 Eb5'), (8, 'A4 A4 A4'), (16, 'A4 A4 Bb5 A5 Eb5 A4'), (26, 'A4 A4'))),
    # Shredded FM in 32nd bursts
    _cfg('shred', 'lead', -17, '32n', 'FMSynth', _SHRED,
         [_dist(0.6, 0.5), _pingpong('16n', 0.35, 0.3)],
         _phrase(64, (4, 'A4 A4 A4 A4 A4 Bb4 A4 A4'), (24, 'A4 A4 Eb5 Eb5'), (36, 'A4 A4 A4 A4 A4 A4'),
                 (52, 'A4 Bb4 A4 Eb5 A4 E5 A4 Bb4 A4 A4')),
         subdivision='32n'),
    # Yelps — a vowel-ish filter chirping in gaps
    _cfg('yelp', 'lead', -15, '16n', 'MonoSynth', _SCREAM,
         [_dist(0.7, 0.55), _filt('highpass', 500, 1), _pingpong('8n', 0.3, 0.25)],
         _phrase(32, (2, 'A5'), (5, 'A5 Bb5'), (10, 'A5'), (14, 'Eb6 A5'), (18, 'A5'), (21, 'A5 Bb5'),
                 (26, 'A5 Eb6 A5 Bb5 A5'))),
]

_NOISE = [
    # Distorted noise bursts on the off-16ths
    _cfg('noise_burst', 'perc', -18, '32n', 'NoiseSynth',
         {'noise': {'type': 'white'}, 'envelope': {'attack': 0.001, 'decay': 0.03, 'sustain': 0, 'release': 0.01}},
         [_dist(0.8, 0.6), _filt('bandpass', 2500, 3)],
         _phrase(32, (3, 'C4'), (7, 'C4 - C4'), (15, 'C4'), (19, 'C4'), (23, 'C4 - C4'), (29, 'C4 C4 C4'))),
    # A grinding sweep across each bar
    _cfg('grind', 'perc', -19, '1m', 'NoiseSynth',
         {'noise': {'type': 'pink'}, 'envelope': {'attack': 0.3, 'decay': 0.1, 'sustain': 0.9, 'release': 0.1}},
         [_dist(0.7, 0.6), _filt('bandpass', 1200, 6)],
         _phrase(32, (0, 'C4'), (16, 'C4')),
         automation=[_auto('effect:1:frequency', 400, 5000, 'tri')]),
]


class PsycoreTrackGenerator(BaseTrackGenerator):
    """Psycore: the extreme end. Hi-tech's speed without its polish: dark, distorted and relentless."""
    GENRE = GenreType.PSYCORE
    BPM_RANGE = (185, 220)
    LEVEL_DB = -5.6
    PROFILE = GenreProfile(
        drums='Tiny, distorted four-on-the-floor kick at extreme speed; hats blur into a hiss',
        bass='Rolling K-B-B-B through heavy distortion, crawling in semitones and tritones',
        signature='Screams, shredded noise and yelps; chaos with no melody',
        mood='Dark, distorted, relentless',
        key_trait='mood',
        kick_pattern='four',
        bass_pattern='rolling',
    )
    KEY_ROLES = ('lead', 'bass')
    SIDECHAIN_DEPTH = 1.0
    SIDECHAIN_RELEASE = 0.12

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_BASSES))
        hihat = copy.deepcopy(cls._pick(_HIHATS))
        kick['pattern']['velocities'] = _vel_kick(kick['pattern']['steps'])
        bass['pattern']['velocities'] = _vel_flat(bass['pattern']['steps'], 0.85, 0.95)
        hihat['pattern']['velocities'] = _vel_groove(hihat['pattern']['steps'])
        layers = [kick, bass, hihat]

        if random.random() < 0.6:
            open_hat = copy.deepcopy(cls._pick(_OPEN_HATS))
            open_hat['pattern']['velocities'] = _vel_flat(open_hat['pattern']['steps'], 0.6, 0.8)
            layers.append(open_hat)

        for chaos in random.sample(_CHAOS, 1):
            chaos = copy.deepcopy(chaos)
            steps = chaos['pattern']['steps']
            chaos['pattern']['velocities'] = _vel(steps, accent_prob=0.3, ghost_prob=0.0)
            if chaos['instrument']['type'] == 'MonoSynth':
                chaos['pattern']['slides'] = _slides(steps, 0.7)
            layers.append(chaos)

        noise = copy.deepcopy(cls._pick(_NOISE))
        noise['pattern']['velocities'] = _vel(noise['pattern']['steps'], accent_prob=0.3, ghost_prob=0.1)
        layers.append(noise)

        cls._apply_key_coherence(layers)
        return layers
