import {EnumDisplay} from '../../common/string-display/enum-display';

export type GenreFamilyId = 'psyProg' | 'psyDay' | 'psyNight' | 'psyFast' | 'chill' | 'bass' | 'tek' | 'techno' | 'house';
export type GenreRole = 'kick' | 'snare' | 'hihat' | 'perc' | 'bass' | 'sub' | 'lead' | 'stab' | 'pad';

// Genre names are proper names and stay in English in every language.

export class GenreTypeDisplay extends EnumDisplay {
  override data: Record<string, string> = {
    progressive_psy: 'Progressive Psy',
    zenonesque: 'Zenonesque',
    psytech: 'Psytech',
    goa: 'Goa Trance',
    full_on: 'Full-On',
    psytrance: 'Psytrance',
    twilight: 'Twilight',
    forest: 'Forest Psy',
    dark_psy: 'Dark Psy',
    hightek: 'Hi-Tech Psy',
    psycore: 'Psycore',
    psychill: 'Psychill',
    downtempo: 'Downtempo',
    ambient: 'Ambient',
    dub: 'Dub',
    psy_bass: 'Psybass',
    drum_and_bass: 'Drum & Bass',
    jungle: 'Jungle',
    tek: 'Tek',
    techno: 'Techno',
    hard_techno: 'Hard Techno',
    acid_techno: 'Acid Techno',
    minimal_techno: 'Minimal Techno',
    melodic_techno: 'Melodic Techno',
    house: 'House',
  };

  // The families of the Easy mode. Their names are translated (GENRE_STRINGS.families); the ids are what
  // settings store. Psytrance is split four ways, by the tempo and mood bands of the style key
  // (genre-trainer/genre-key.ts), so Easy mode trains the first split the key makes.
  families: {id: GenreFamilyId; genres: string[]}[] = [
    {id: 'psyProg', genres: ['progressive_psy', 'zenonesque', 'psytech']},
    {id: 'psyDay', genres: ['goa', 'full_on', 'psytrance']},
    {id: 'psyNight', genres: ['twilight', 'forest', 'dark_psy']},
    {id: 'psyFast', genres: ['hightek', 'psycore']},
    {id: 'chill', genres: ['psychill', 'downtempo', 'ambient', 'dub']},
    {id: 'bass', genres: ['psy_bass', 'drum_and_bass', 'jungle']},
    {id: 'tek', genres: ['tek']},
    {id: 'techno', genres: ['techno', 'hard_techno', 'acid_techno', 'minimal_techno', 'melodic_techno']},
    {id: 'house', genres: ['house']},
  ];

  // Layer roles in mix order (drums first), as the reveal's solo/mute chips show them. Their names are
  // translated (GENRE_STRINGS.roles).
  roleOrder: GenreRole[] = ['kick', 'snare', 'hihat', 'perc', 'bass', 'sub', 'lead', 'stab', 'pad'];
}
