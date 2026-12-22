// The genre key: a listener's decision tree, one question at a time, ending at a genre. On a miss the
// reveal shows the question where the real genre and the guessed one part ways, which is the thing to
// listen for next time. The questions and answers are translated (GENRE_STRINGS.key.nodes, same order
// as the targets here); a target is another question or a genre id.
export type KeyNodeId =
  | 'start' | 'beat' | 'chill' | 'breaks' | 'tempo' | 'slow' | 'technos' | 'mid' | 'prog' | 'bright'
  | 'night' | 'fast' | 'fastpsy' | 'hard' | 'vfast';

export const GENRE_KEY: Record<KeyNodeId, string[]> = {
  start: ['tempo', 'beat'],
  beat: ['chill', 'breaks', 'psy_bass'],
  chill: ['ambient', 'dub', 'psychill', 'downtempo'],
  breaks: ['jungle', 'drum_and_bass'],
  tempo: ['slow', 'mid', 'bright', 'night', 'fast', 'vfast'],
  slow: ['house', 'technos'],
  technos: ['techno', 'acid_techno', 'minimal_techno', 'melodic_techno'],
  mid: ['prog', 'technos'],
  prog: ['progressive_psy', 'zenonesque', 'psytech'],
  bright: ['full_on', 'goa', 'psytrance', 'twilight'],
  night: ['twilight', 'forest', 'dark_psy', 'goa', 'hard_techno'],
  fast: ['fastpsy', 'hard'],
  fastpsy: ['hightek', 'dark_psy', 'forest'],
  hard: ['tek', 'hard_techno'],
  vfast: ['hightek', 'psycore'],
};

export interface KeySplit {
  node: KeyNodeId;
  // Indexes into the node's answers: the one that leads to the real genre, and to the other one.
  actualAnswer: number;
  otherAnswer: number;
}

function isNode(target: string): target is KeyNodeId {
  return target in GENRE_KEY;
}

function reaches(target: string, genre: string): boolean {
  return isNode(target) ? GENRE_KEY[target].some(next => reaches(next, genre)) : target === genre;
}

/** The first question whose answers send the two genres different ways, or null when the key holds
 *  one of them nowhere. A genre can sit under several answers (twilight is both "bright" and
 *  "night"); the walk follows an answer the two share for as long as there is one. `bpm` is the
 *  played track's tempo. */
// Upper edges of the tempo question's answers, in the order of GENRE_KEY.tempo.
const TEMPO_EDGES = [132, 140, 148, 156, 175];

export function keySplit(actual: string, other: string, bpm?: number): KeySplit | null {
  let node: KeyNodeId = 'start';
  for (;;) {
    const targets = GENRE_KEY[node];
    const shared = targets.find(target => isNode(target) && reaches(target, actual) && reaches(target, other));
    if (shared !== undefined && isNode(shared)) {
      node = shared;
      continue;
    }
    let actualAnswer = targets.findIndex(target => reaches(target, actual));
    if (node === 'tempo' && bpm !== undefined) {
      // A genre can span several tempo answers; say the one this track is actually in.
      const band = TEMPO_EDGES.filter(edge => bpm >= edge).length;
      if (reaches(targets[band], actual)) { actualAnswer = band; }
    }
    const otherAnswer = targets.findIndex(target => reaches(target, other));
    if (actualAnswer < 0 || otherAnswer < 0 || actualAnswer === otherAnswer) { return null; }
    return {node, actualAnswer, otherAnswer};
  }
}
