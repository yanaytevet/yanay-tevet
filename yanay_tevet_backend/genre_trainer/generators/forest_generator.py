import copy
import random
from typing import Any

from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import (
    BaseTrackGenerator, GenreProfile, _vel, _vel_flat, _vel_groove, _vel_kick,
)
from genre_trainer.generators.dark_psy_generator import (
    _FILLS, _FOREST_BASSES, _FOREST_GLITCHES, _FOREST_TEXTURES, _FOREST_TWEAKS, _HIHATS, _KICKS, _WOOD_PERCS,
)


class ForestTrackGenerator(BaseTrackGenerator):
    """Forest psy: the night-time tempo and kick of dark psy, but alive instead of menacing — a
    resonant bass that talks, wet squelches, woody clicks, and synthetic sounds that make you picture
    a forest at night. The pools live in dark_psy_generator.py, next to the dark ones they are told
    apart from."""
    GENRE = GenreType.FOREST
    BPM_RANGE = (146, 156)
    LEVEL_DB = -5.5
    PROFILE = GenreProfile(
        drums='Firm four-on-the-floor kick; woody clicks and shakers around it',
        bass='Rolling K-B-B-B with a rubbery, resonant squelch on every note',
        signature='Twisted, glitchy, wet sounds: drips, chirps, bubbling tweaks, a canopy of noise',
        mood='Twisted and alive, like a forest at night',
        key_trait='signature',
        kick_pattern='four',
        bass_pattern='rolling',
    )
    KEY_ROLES = ('lead', 'pad', 'perc', 'bass')
    SIDECHAIN_DEPTH = 1.0
    SIDECHAIN_RELEASE = 0.18

    @classmethod
    def _generate_layers(cls) -> list[dict[str, Any]]:
        kick = copy.deepcopy(cls._pick(_KICKS))
        bass = copy.deepcopy(cls._pick(_FOREST_BASSES))
        hihat = copy.deepcopy(cls._pick(_HIHATS))
        kick['pattern']['velocities'] = _vel_kick(kick['pattern']['steps'])
        bass['pattern']['velocities'] = _vel_flat(bass['pattern']['steps'], 0.82, 0.94)
        hihat['pattern']['velocities'] = _vel_groove(hihat['pattern']['steps'])
        layers = [kick, bass, hihat]

        tweak = copy.deepcopy(cls._pick(_FOREST_TWEAKS))
        tweak['pattern']['velocities'] = _vel(tweak['pattern']['steps'], accent_prob=0.25, ghost_prob=0.05)
        layers.append(tweak)

        texture = copy.deepcopy(cls._pick(_FOREST_TEXTURES))
        texture['pattern']['velocities'] = _vel(texture['pattern']['steps'], accent_prob=0.2, ghost_prob=0.1)
        layers.append(texture)

        wood = copy.deepcopy(cls._pick(_WOOD_PERCS))
        wood['pattern']['velocities'] = _vel(wood['pattern']['steps'], accent_prob=0.25, ghost_prob=0.2)
        layers.append(wood)

        glitch = cls._maybe(_FOREST_GLITCHES, 0.6)
        if glitch is not None:
            glitch = copy.deepcopy(glitch)
            glitch['pattern']['velocities'] = _vel(glitch['pattern']['steps'], accent_prob=0.3, ghost_prob=0.15)
            layers.append(glitch)

        if random.random() < 0.4:
            layers.append(copy.deepcopy(cls._pick(_FILLS)))

        cls._apply_key_coherence(layers)
        return layers
