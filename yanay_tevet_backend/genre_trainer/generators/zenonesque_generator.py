import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _GATE, _auto, _cfg, _delay, _filt, _phrase, _pingpong, _psy_bass, _reverb,
    _roll, _vel, _vel_flat,
)
from genre_trainer.generators.progressive_psy_generator import _KICKS, _OPEN_HATS, _PERCS, _vel_shuffle

# ---------------------------------------------------------------------------
# BASSES — the bass does the talking. A deep gated roll, but never the plain
# K-B-B-B: notes drop out, octaves pop, the phrase changes shape between the two
# bars, and the filter opens and shuts over the loop. Written on A1; '-' rests.
# ---------------------------------------------------------------------------
_DEEP = _psy_bass(80, 4.0, 0.07, hold=0.25, q=2.5)
_TALK = _psy_bass(95, 4.4, 0.09, hold=0.2, q=6)

_BASSES = [
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DEEP, [_filt('lowpass', 1400, 2)],
         _roll('A1 A1 A1', 'A1 - A1', 'A1 A1 A2', '- A1 A1',
               'A1 A1 A1', 'A1 - A1', 'A2 - A1', 'A1 G1 A1'),
         automation=[_auto('effect:0:frequency', 500, 2600, 'tri')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _TALK, [_filt('lowpass', 1600, 2)],
         _roll('A1 A1 -', 'A1 A1 A1', '- A1 A1', 'A1 A2 A1',
               'A1 A1 -', 'A1 A1 A1', '- A1 C2', 'A1 - A1'),
         automation=[_auto('effect:0:frequency', 400, 3000, 'ramp')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _DEEP, [_filt('lowpass', 1500, 2)],
         _roll('A1 - A1', 'A1 A1 -', 'A1 - A1', 'A2 A1 A1',
               'A1 - A1', 'A1 A1 -', 'A1 A1 A1', '- E2 A1'),
         automation=[_auto('effect:0:frequency', 450, 2400, 'tri')]),
    _cfg('bass', 'bass', -4, _GATE, 'MonoSynth', _TALK, [_filt('lowpass', 1800, 2)],
         _roll('A1 A1 A1', '- A1 A1', 'A1 A1 A1', '- A2 A1',
               'A1 A1 A1', '- A1 A1', 'G1 G1 -', 'A1 A2 A1'),
         automation=[_auto('effect:0:frequency', 500, 3200, 'tri')]),
]

# ---------------------------------------------------------------------------
# QUIRKS — the little sounds: one or two odd blips, clicks and rubbery bloops
# per bar, thrown into a delay. No tune and no chords; the space is the point.
# ---------------------------------------------------------------------------
_QUIRKS = [
    # Rubber bloop — a membrane swept down, answered by its own echo
    _cfg('bloop', 'perc', -16, '16n', 'MembraneSynth',
         {'pitchDecay': 0.09, 'octaves': 3,
          'envelope': {'attack': 0.001, 'decay': 0.12, 'sustain': 0, 'release': 0.04}},
         [_pingpong('8n.', 0.45, 0.4)], _phrase(32, (6, 'A4'), (21, 'E5'), (27, 'A4')), pan=0.3),
    # Glass blips — FM, high and dry
    _cfg('blip', 'perc', -19, '16n', 'FMSynth',
         {'harmonicity': 3.01, 'modulationIndex': 14,
          'envelope': {'attack': 0.001, 'decay': 0.05, 'sustain': 0, 'release': 0.02},
          'modulationEnvelope': {'attack': 0.001, 'decay': 0.03, 'sustain': 0, 'release': 0.02}},
         [_delay('8n.', 0.5, 0.4)], _phrase(32, (3, 'A5'), (10, 'A5 E6'), (19, 'A5'), (29, 'D6')), pan=-0.3),
    # Croak — a resonant filter ping with no body
    _cfg('croak', 'perc', -18, '16n', 'MonoSynth',
         {'oscillator': {'type': 'square'}, 'filter': {'Q': 14, 'type': 'bandpass', 'rolloff': -24},
          'envelope': {'attack': 0.001, 'decay': 0.07, 'sustain': 0, 'release': 0.03},
          'filterEnvelope': {'attack': 0.001, 'decay': 0.06, 'sustain': 0, 'release': 0.03,
                             'baseFrequency': 300, 'octaves': 3.5}},
         [_delay('16n', 0.45, 0.35), _reverb(1.0, 0.15)],
         _phrase(32, (7, 'A3 A3'), (14, 'A3'), (23, 'A3 - A3')), pan=0.2),
    # Tick cloud — a burst of noise ticks that answers itself across the stereo field
    _cfg('ticks', 'perc', -20, '32n', 'NoiseSynth',
         {'noise': {'type': 'white'}, 'envelope': {'attack': 0.001, 'decay': 0.012, 'sustain': 0, 'release': 0.01}},
         [_filt('bandpass', 4500, 6), _pingpong('8n', 0.4, 0.35)],
         _phrase(64, (12, 'C4 C4 C4 - C4'), (44, 'C4 - C4 C4 C4 C4')), subdivision='32n'),
]


class ZenonesqueTrackGenerator(BaseTrackGenerator):
    """Zenonesque: minimal, groovy, dark progressive in the Zenon Records mould. The bassline carries
    the track and a few quirky sounds decorate it; there is no tune."""
    GENRE = GenreType.ZENONESQUE
    BPM_RANGE = (130, 140)
    LEVEL_DB = -4.1
    PROFILE = GenreProfile(
        drums='Deep, round four-on-the-floor kick; soft offbeat hat and swung shakers',
        bass='A deep rolling bass that keeps changing shape: dropped notes, octave pops, an opening filter',
        signature='A few quirky little sounds (bloops, blips, croaks) in delay; no melody at all',
        mood='Minimal, groovy, quirky',
        key_trait='bass',
        kick_pattern='four',
        bass_pattern='rolling_broken',
    )
    KEY_ROLES = ('bass',)
    SIDECHAIN_DEPTH = 1.0
    SIDECHAIN_RELEASE = 0.22

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_BASSES))
        open_hat = copy.deepcopy(cls._pick(_OPEN_HATS))
        perc = copy.deepcopy(cls._pick(_PERCS))

        kick['pattern']['velocities'] = _vel_flat(kick['pattern']['steps'], 0.92, 1.0)
        bass['pattern']['velocities'] = _vel(bass['pattern']['steps'], accent_prob=0.3, ghost_prob=0.0)
        open_hat['pattern']['velocities'] = _vel_flat(open_hat['pattern']['steps'], 0.55, 0.72)
        perc['pattern']['velocities'] = _vel_shuffle(perc['pattern']['steps'])
        layers = [kick, bass, open_hat, perc]

        for quirk in random.sample(_QUIRKS, random.choice([1, 2])):
            quirk = copy.deepcopy(quirk)
            quirk['pattern']['velocities'] = _vel(quirk['pattern']['steps'], accent_prob=0.3, ghost_prob=0.1)
            layers.append(quirk)

        cls._apply_key_coherence(layers)
        return layers
