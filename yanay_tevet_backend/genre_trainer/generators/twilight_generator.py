import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _GATE, _N, _auto, _cfg, _delay, _dist, _filt, _phrase, _pingpong, _psy_bass,
    _reverb, _roll, _slides, _vel, _vel_flat, _vel_groove, _vel_kick,
)
from genre_trainer.generators.psytrance_generator import _CLOSED_HATS, _FILLS, _OPEN_HATS

# ---------------------------------------------------------------------------
# KICKS — full-on's kick, pushed: more drive, a little shorter for the tempo.
# ---------------------------------------------------------------------------
_KICKS = [
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.024, 'octaves': 7.5,
          'envelope': {'attack': 0.001, 'decay': 0.23, 'sustain': 0, 'release': 0.05}},
         [_dist(0.35, 0.4)], ['G1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.02, 'octaves': 8.5,
          'envelope': {'attack': 0.001, 'decay': 0.21, 'sustain': 0, 'release': 0.05}},
         [_dist(0.25, 0.35)], ['F#1', _N, _N, _N] * 8),
    _cfg('kick', 'kick', 0, '8n', 'MembraneSynth',
         {'pitchDecay': 0.03, 'octaves': 7,
          'envelope': {'attack': 0.001, 'decay': 0.25, 'sustain': 0, 'release': 0.05}},
         [_dist(0.5, 0.45), _filt('lowpass', 4500, 0.7)], ['F1', _N, _N, _N] * 8),
]

# ---------------------------------------------------------------------------
# BASSES — the gated roll with grit, and restless: semitone flicks and octave
# jumps inside the bar instead of full-on's chord changes. Written on A1.
# ---------------------------------------------------------------------------
_GRIT = _psy_bass(120, 4.6, 0.05, hold=0.35, q=1.8)
_BITE = _psy_bass(140, 4.8, 0.045, hold=0.3, q=2.2)

_BASSES = [
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _GRIT, [_dist(0.3, 0.35)],
         _roll('A1 A1 A1', 'A1 A1 A2', 'A1 A1 A1', 'A1 Bb1 A1',
               'A1 A1 A1', 'A1 A1 A2', 'A1 A1 A1', 'C2 Bb1 A1')),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _BITE, [_dist(0.35, 0.4)],
         _roll('A1 A1 A1', 'A1 A1 A1', 'A1 A2 A1', 'A1 A1 Bb1',
               'A1 A1 A1', 'A1 A1 A1', 'A1 A2 A1', 'G1 G#1 A1')),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _GRIT, [_dist(0.4, 0.4)],
         _roll('A1 A1 A2', 'A1 A1 A1', 'A1 A1 A2', 'A1 A1 A1',
               'A1 A1 A2', 'A1 A1 A1', 'Bb1 Bb1 Bb1', 'A1 A2 A1')),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _BITE, [_dist(0.3, 0.35)],
         _roll('A1 A1 A1', 'A1 A1 A1', 'A1 A1 A1', 'A1 A1 A1',
               'A1 A1 A1', 'A1 A1 A1', 'A1 A1 Eb2', 'D2 C2 Bb1')),
]

# ---------------------------------------------------------------------------
# RIFFS — what replaces the tune: short, driven, chromatic figures with gaps,
# never a singable line, and no acid squelch (a resonant 303-style lead reads
# as Goa to the hearing model): hard-edged squares and FM, leaning on the flat
# second and the tritone. Busy rather than eerie — no drones. Root-heavy for key coherence.
# ---------------------------------------------------------------------------
_SCREAM = {
    'oscillator': {'type': 'square'},
    'filter': {'Q': 2, 'type': 'bandpass', 'rolloff': -24},
    'envelope': {'attack': 0.002, 'decay': 0.06, 'sustain': 0.5, 'release': 0.03},
    'filterEnvelope': {'attack': 0.002, 'decay': 0.05, 'sustain': 0.5, 'release': 0.03,
                       'baseFrequency': 900, 'octaves': 2.2},
}
_FM_STING = {
    'harmonicity': 1.5, 'modulationIndex': 34,
    'envelope': {'attack': 0.001, 'decay': 0.09, 'sustain': 0.1, 'release': 0.03},
    'modulationEnvelope': {'attack': 0.001, 'decay': 0.06, 'sustain': 0.2, 'release': 0.03},
}

_RIFFS = [
    # Stuttered root, then a chromatic climb thrown into the delay
    _cfg('lead', 'lead', -15, '16n', 'MonoSynth', _SCREAM,
         [_dist(0.4, 0.4), _filt('lowpass', 3000, 2), _pingpong('8n.', 0.35, 0.25)],
         _phrase(32, (2, 'A4 A4'), (6, 'A4 A4'), (10, 'A4 Bb4 A4 Eb5'), (18, 'A4 A4'), (22, 'A4 A4'),
                 (26, 'Eb5 E5 Bb4 A4')),
         automation=[_auto('effect:1:frequency', 1200, 6000, 'ramp')]),
    # FM stings answering each other an octave apart
    _cfg('lead', 'lead', -14, '16n', 'FMSynth', _FM_STING,
         [_dist(0.3, 0.3), _delay('16n', 0.4, 0.25), _reverb(1.2, 0.15)],
         _phrase(32, (3, 'A4'), (5, 'A5 A5'), (11, 'A4'), (13, 'Bb5 A5'), (19, 'A4'), (21, 'A5 A5'),
                 (25, 'A4 C5 A4 Eb5 A4 Bb4'))),
    # A rising siren of slides, cut off, twice
    _cfg('lead', 'lead', -16, '16n', 'MonoSynth', _SCREAM,
         [_dist(0.5, 0.45), _filt('lowpass', 4000, 2), _delay('8n', 0.3, 0.2)],
         _phrase(32, (0, 'A4 A4 Bb4 Eb5 A5'), (8, 'A4 A4'), (16, 'A4 A4 Bb4 E5 Bb5'), (24, 'A4 A4 A4'))),
    # Machine-gun 16ths that open up through the filter
    _cfg('lead', 'lead', -16, '16n', 'FMSynth', _FM_STING,
         [_filt('lowpass', 1500, 4), _dist(0.35, 0.35), _pingpong('8n.', 0.3, 0.2)],
         _phrase(32, (4, 'A4 A4 A4 A4 A4 A4 Bb4 A4'), (20, 'A4 A4 A4 A4 A4 A4 C5 Bb4 A4 A4')),
         automation=[_auto('effect:0:frequency', 700, 7000, 'ramp')]),
]

# Sweeps and zaps between the riffs.
_FX = [
    _cfg('zap', 'perc', -17, '8n', 'MembraneSynth',
         {'pitchDecay': 0.18, 'octaves': 6,
          'envelope': {'attack': 0.001, 'decay': 0.22, 'sustain': 0, 'release': 0.05}},
         [_dist(0.3, 0.3), _pingpong('8n.', 0.45, 0.35)],
         _phrase(32, (6, 'A4'), (14, 'A4'), (22, 'A4'), (29, 'A4 - A4'))),
    _cfg('noise_rise', 'perc', -18, '2n', 'NoiseSynth',
         {'noise': {'type': 'white'}, 'envelope': {'attack': 0.7, 'decay': 0.05, 'sustain': 1, 'release': 0.05}},
         [_filt('bandpass', 3000, 4), _reverb(1.2, 0.3)],
         _phrase(32, (8, 'C4'), (24, 'C4')),
         automation=[_auto('effect:0:frequency', 800, 7000, 'ramp')]),
]


class TwilightTrackGenerator(BaseTrackGenerator):
    """Twilight: night full-on. Harder, less melodic and more chaotic than full-on, without the
    horror of dark psy."""
    GENRE = GenreType.TWILIGHT
    BPM_RANGE = (146, 156)
    LEVEL_DB = -5.8
    PROFILE = GenreProfile(
        drums='Driven, punchy four-on-the-floor kick; offbeat open hi-hat over 16ths',
        bass='Rolling K-B-B-B with grit, restless: semitone flicks and octave jumps',
        signature='Short, distorted, chromatic riffs with gaps, sirens and zaps instead of a tune',
        mood='Intense, chaotic, psychedelic, but not scary',
        key_trait='signature',
        kick_pattern='four',
        bass_pattern='rolling',
    )
    KEY_ROLES = ('lead', 'bass')
    SIDECHAIN_DEPTH = 1.0
    SIDECHAIN_RELEASE = 0.18

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_BASSES))
        open_hat = copy.deepcopy(cls._pick(_OPEN_HATS))
        closed_hat = copy.deepcopy(cls._pick(_CLOSED_HATS))
        riff = copy.deepcopy(cls._pick(_RIFFS))

        kick['pattern']['velocities'] = _vel_kick(kick['pattern']['steps'])
        bass['pattern']['velocities'] = _vel_flat(bass['pattern']['steps'], 0.84, 0.94)
        open_hat['pattern']['velocities'] = _vel_flat(open_hat['pattern']['steps'], 0.7, 0.88)
        closed_hat['pattern']['velocities'] = _vel_groove(closed_hat['pattern']['steps'])
        steps = riff['pattern']['steps']
        riff['pattern']['velocities'] = _vel(steps, accent_prob=0.3, ghost_prob=0.0)
        if riff['instrument']['type'] == 'MonoSynth':
            riff['pattern']['slides'] = _slides(steps, 0.25)
        layers = [kick, bass, open_hat, closed_hat, riff]

        if random.random() < 0.7:
            fx = copy.deepcopy(cls._pick(_FX))
            fx['pattern']['velocities'] = _vel(fx['pattern']['steps'], accent_prob=0.2, ghost_prob=0.0)
            layers.append(fx)
        if random.random() < 0.5:
            layers.append(copy.deepcopy(cls._pick(_FILLS)))

        cls._apply_key_coherence(layers)
        return layers
