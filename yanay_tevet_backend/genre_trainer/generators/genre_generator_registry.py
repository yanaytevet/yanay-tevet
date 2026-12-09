from genre_trainer.enums.genre_type import GenreType
from genre_trainer.generators.base_track_generator import BaseTrackGenerator
from genre_trainer.generators.acid_techno_generator import AcidTechnoTrackGenerator
from genre_trainer.generators.ambient_generator import AmbientTrackGenerator
from genre_trainer.generators.dark_psy_generator import DarkPsyTrackGenerator
from genre_trainer.generators.downtempo_generator import DowntempoTrackGenerator
from genre_trainer.generators.drum_and_bass_generator import DrumAndBassTrackGenerator
from genre_trainer.generators.dub_generator import DubTrackGenerator
from genre_trainer.generators.forest_generator import ForestTrackGenerator
from genre_trainer.generators.full_on_generator import FullOnTrackGenerator
from genre_trainer.generators.goa_generator import GoaTrackGenerator
from genre_trainer.generators.hard_techno_generator import HardTechnoTrackGenerator
from genre_trainer.generators.hightek_generator import HightekTrackGenerator
from genre_trainer.generators.house_generator import HouseTrackGenerator
from genre_trainer.generators.jungle_generator import JungleTrackGenerator
from genre_trainer.generators.melodic_techno_generator import MelodicTechnoTrackGenerator
from genre_trainer.generators.minimal_techno_generator import MinimalTechnoTrackGenerator
from genre_trainer.generators.progressive_psy_generator import ProgressivePsyTrackGenerator
from genre_trainer.generators.psy_bass_generator import PsyBassTrackGenerator
from genre_trainer.generators.psychill_generator import PsychillTrackGenerator
from genre_trainer.generators.psycore_generator import PsycoreTrackGenerator
from genre_trainer.generators.psytech_generator import PsytechTrackGenerator
from genre_trainer.generators.psytrance_generator import PsytranceTrackGenerator
from genre_trainer.generators.techno_generator import TechnoTrackGenerator
from genre_trainer.generators.tek_generator import TekTrackGenerator
from genre_trainer.generators.twilight_generator import TwilightTrackGenerator
from genre_trainer.generators.zenonesque_generator import ZenonesqueTrackGenerator

GENRE_GENERATORS: dict[GenreType, type[BaseTrackGenerator]] = {
    GenreType.ACID_TECHNO: AcidTechnoTrackGenerator,
    GenreType.AMBIENT: AmbientTrackGenerator,
    GenreType.DARK_PSY: DarkPsyTrackGenerator,
    GenreType.DOWNTEMPO: DowntempoTrackGenerator,
    GenreType.DRUM_AND_BASS: DrumAndBassTrackGenerator,
    GenreType.DUB: DubTrackGenerator,
    GenreType.FOREST: ForestTrackGenerator,
    GenreType.FULL_ON: FullOnTrackGenerator,
    GenreType.GOA: GoaTrackGenerator,
    GenreType.HARD_TECHNO: HardTechnoTrackGenerator,
    GenreType.HIGHTEK: HightekTrackGenerator,
    GenreType.HOUSE: HouseTrackGenerator,
    GenreType.JUNGLE: JungleTrackGenerator,
    GenreType.MELODIC_TECHNO: MelodicTechnoTrackGenerator,
    GenreType.MINIMAL_TECHNO: MinimalTechnoTrackGenerator,
    GenreType.PROGRESSIVE_PSY: ProgressivePsyTrackGenerator,
    GenreType.PSY_BASS: PsyBassTrackGenerator,
    GenreType.PSYCHILL: PsychillTrackGenerator,
    GenreType.PSYCORE: PsycoreTrackGenerator,
    GenreType.PSYTECH: PsytechTrackGenerator,
    GenreType.PSYTRANCE: PsytranceTrackGenerator,
    GenreType.TECHNO: TechnoTrackGenerator,
    GenreType.TEK: TekTrackGenerator,
    GenreType.TWILIGHT: TwilightTrackGenerator,
    GenreType.ZENONESQUE: ZenonesqueTrackGenerator,
}
