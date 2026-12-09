import {PluralForms} from '../../shared/i18n/strings';

// Genre trainer strings. This file is the contract: every other language's file is typed against it.
// Genre and family names are proper names and stay in English (`shared/string-display/genre-type-display.ts`);
// the genres' listening profiles come from the backend and are shown as they are.
export const en = {
  // Page
  title: 'Genre Trainer',
  subtitle: 'Listen and identify the electronic music genre',
  streak: 'Streak',
  correct: 'Correct',
  nextTrack: 'Next Track',
  errors: {
    loadTrack: 'Failed to load track. Is the backend running?',
    loadCompare: 'Failed to load the comparison track.',
  },

  // Player
  player: {
    clickToStop: 'Click to stop',
    pressPlay: 'Press Play to start',
    loadingTrack: 'Loading track...',
    auto: 'Auto',
    volume: 'Volume',
    play: 'Play',
    stop: 'Stop',
    settings: 'Training settings',
    selectFamilies: 'Select at least 2 families in settings',
    selectGenres: 'Select at least 2 genres in settings',
  },

  // Guessing and focus
  whatFamily: 'What family of genres is this?',
  whatGenre: 'What genre is this?',
  trainOn: 'Train on',
  all: 'All',

  // Settings dialog
  config: {
    title: 'Training Configuration',
    difficulty: 'Difficulty',
    hard: 'Hard',
    easy: 'Easy',
    autoStop: 'Auto-stop',
    fewerRepetitions: 'Fewer repetitions',
    moreRepetitions: 'More repetitions',
    // Shown after the number, which sits in its own box.
    repetitions: {one: 'repetition', other: 'repetitions'} as PluralForms,
    repetitionsNeverStops: 'repetitions (never stops)',
    mixUps: 'Genres you mix up',
    resetProgress: 'Reset progress',
    resetPending: 'Your record and mix-ups will be cleared when you apply.',
    confusionRow: '{actual} taken for {guessed}',
    noMixUps: 'No mix-ups yet. Wrong guesses in Hard mode show up here.',
    cancel: 'Cancel',
    apply: 'Apply',
    resetTitle: 'Reset your progress?',
    resetText: 'Your per-genre record and the list of genres you mix up are cleared when you apply.',
    reset: 'Reset',
  },

  // The reveal after a guess
  reveal: {
    correct: 'Correct!',
    notQuite: 'Not quite.',
    youGuessed: 'You guessed {genre}.',
    familyLabel: 'Family:',
    genreLabel: 'Genre:',
    giveaway: 'What gave it away — {trait}:',
    whyNot: 'Why it’s {actual}, not {other}',
    verdicts: {
      veryClose: 'Very close',
      close: 'Close',
      notClose: 'Not close',
    },
    // The first sentence of the explanation: how the two genres relate.
    sameFamilyOverlap: 'Same family, overlapping tempo.',
    sameFamilyFaster: 'Same family, but {actual} is faster ({actualRange} vs {otherRange} BPM).',
    sameFamilySlower: 'Same family, but {actual} is slower ({actualRange} vs {otherRange} BPM).',
    differentFamiliesOverlap: 'Different families, overlapping tempo.',
    differentFamiliesFaster: 'Different families; {actual} is faster ({actualRange} vs {otherRange} BPM).',
    differentFamiliesSlower: 'Different families; {actual} is slower ({actualRange} vs {otherRange} BPM).',
    // The second sentence: the trait that tells them apart.
    givesItAway: {
      tempo: 'The tempo gives it away.',
      drums: 'The drums give it away.',
      bass: 'The bass gives it away.',
      signature: 'The signature sound gives it away.',
      mood: 'The mood gives it away.',
    },
    // Joins the two sentences above.
    sentenceSeparator: ' ',
    columnThisTrack: '{genre} · this track',
    columnOther: '{genre} · {note}',
    noteYourGuess: 'your guess',
    noteClosest: 'closest in the family you picked',
    tempoThisTrack: '{range} BPM (this track: {bpm})',
    tipTempo: 'Next time, feel the tempo: {actual} runs at {actualRange} BPM, {other} at {otherRange}.',
    // {description} is the genre's profile text from the backend.
    tipListenFor: {
      drums: 'Next time, listen for the drums — {description}.',
      bass: 'Next time, listen for the bass — {description}.',
      signature: 'Next time, listen for the signature sound — {description}.',
      mood: 'Next time, listen for the mood — {description}.',
    },
    compare: 'Compare A/B',
    stopComparing: 'Stop comparing',
    whichTrack: 'Which track to play',
    thisTrack: 'This track',
    loading: 'Loading…',
    yourGuess: 'Your guess: {genre}',
    switching: 'Switching every two loops, both in the same key.',
    listenCloser: 'Listen closer',
    tapMode: 'What tapping a part does',
    solo: 'Solo',
    mute: 'Mute',
    fullMix: 'Full mix',
    keyRoleHint: 'The part that gives {genre} away: {part}',
    thisTrackBpm: 'This track:',
    guessTrackBpm: 'your guess’s track:',
    record: 'Your record on {genre}:',
    takenFor: 'You’ve taken it for',
    familyHeading: '{family} family',
  },

  // The families of the Easy mode.
  families: {
    psyProg: 'Psy: Progressive',
    psyDay: 'Psy: Day',
    psyNight: 'Psy: Night',
    psyFast: 'Psy: Fast',
    chill: 'Chill',
    bass: 'Bass Music',
    tek: 'Tek / Free Party',
    techno: 'Techno',
    house: 'House',
  },

  // The style key (genre-key.ts): the question that separates two styles, shown on a miss. Each node's
  // answers are in the order of its targets there. Style names inside the text stay in English.
  key: {
    heading: 'The question that separates them',
    byEar: 'By ear:',
    nodes: {
      start: {
        q: 'Is there a kick on every beat, steady like a clock?',
        ear: 'Tap your foot. Four even thumps a bar, no gaps, no swing.',
        a: ['Yes, steady four-on-the-floor', 'No: broken, halftime, or no beat at all'],
      },
      beat: {
        q: 'How does the beat move?',
        ear: 'Is it slow and floating, racing breakbeats, or heavy drops at half speed?',
        a: ['Slow and floating, under about 120 BPM', 'Fast breakbeats, snare on 2 and 4', 'Heavy halftime drops with psy squelches'],
      },
      chill: {
        q: 'What carries it?',
        ear: 'Listen for what is on top once you stop waiting for a drop.',
        a: ['No beat at all, just pads and textures', 'Deep reggae bass, echoing snares and offbeat chords', 'Psy sounds: squelches and cosmic pads', 'A laid-back groove with world or organic sounds'],
      },
      breaks: {
        q: 'Chopped and raw, or clean and rolling?',
        ear: 'Jungle chops up old drum breaks over a deep sub; drum & bass is a tight two-step with a growling bass.',
        a: ['Chopped breaks over a deep sub bass', 'A clean two-step with a growling bass'],
      },
      tempo: {
        q: 'Roughly how fast is it?',
        ear: 'Count the kicks for 15 seconds and multiply by 4, or tap along in a BPM app.',
        a: ['Under about 132: groovy, unhurried', '132–140: driving but steady', '140–148: bright and energetic', '148–156: intense, night-time', '156–175: very fast', 'Over 175: frantic'],
      },
      slow: {
        q: 'Warm and bouncy, or dry and hypnotic?',
        ear: 'Offbeat open hats and chords mean house; bare loops and a heavy kick mean techno.',
        a: ['Warm and bouncy', 'Dry and hypnotic'],
      },
      technos: {
        q: 'What sits on top of the kick?',
        ear: 'Take the kick away in your head: what is left tells you the kind of techno.',
        a: ['A rumble and one-note stabs', 'A squelching 303 line that slides', 'Almost nothing: clicks and a tiny groove', 'Arpeggios and big emotional pads'],
      },
      mid: {
        q: 'Between the kicks, does the bass roll?',
        ear: 'Psy bass fills the gaps: kick-bass-bass-bass. In techno the kick is the bass, or the bass sits off the kick.',
        a: ['Yes, it rolls', 'No, the kick carries it'],
      },
      prog: {
        q: 'What drives it?',
        ear: 'The lead, the groove, or the kick?',
        a: ['A smooth, melodic lead that builds slowly', 'A minimal groove with quirky little sounds', 'A techno-hard kick, dark and driving'],
      },
      bright: {
        q: 'What do the leads sound like?',
        ear: 'Happy and big, layered and acid, squelchy with no tune, or harder and chaotic?',
        a: ['Big bright leads and a happy groove', 'Layered melodies, 303 acid, Eastern scales', 'Squelches and zaps, hardly a tune', 'Harder, chaotic, less melodic'],
      },
      night: {
        q: 'What is the mood?',
        ear: 'Not how dark the room feels: what the sounds themselves do.',
        a: ['Intense and chaotic, but not scary', 'Twisted and alive: you picture a forest', 'Gritty, distorted, horror-movie', 'Melodic and comfortable', 'No rolling bass: a distorted kick is the bass'],
      },
      fast: {
        q: 'Is there still a rolling psy bass?',
        ear: 'Listen under the kick for the kick-bass-bass-bass roll.',
        a: ['Yes, it rolls', 'No, the kick is distorted and is the bass'],
      },
      fastpsy: {
        q: 'Crisp and clean, or dirty and distorted?',
        ear: 'Hi-tech sounds precise and cosmic; dark sounds gritty and creepy.',
        a: ['Crisp, precise, cosmic', 'Gritty, creepy, distorted', 'Twisted forest sounds, under about 156 BPM'],
      },
      hard: {
        q: 'What is on top of the kick?',
        ear: 'Acid loops or industrial loops?',
        a: ['Raw acid 303 loops, a free-party feel', 'Industrial loops and a rumbling kick'],
      },
      vfast: {
        q: 'Clean and cosmic, or dark chaos?',
        ear: 'Is it still musical, or is it pressure and noise?',
        a: ['Crisp, cosmic, still musical', 'Dark, distorted, relentless'],
      },
    },
  },

  traits: {
    tempo: 'Tempo',
    drums: 'Drums',
    bass: 'Bass',
    signature: 'Signature sound',
    mood: 'Mood',
  },

  // Layer roles, as the reveal's solo/mute chips show them.
  roles: {
    kick: 'Kick',
    snare: 'Snare / clap',
    hihat: 'Hi-hats',
    perc: 'Percussion',
    bass: 'Bass',
    sub: 'Sub',
    lead: 'Lead',
    stab: 'Stabs',
    pad: 'Pads',
  },
};

export type GenreStrings = typeof en;
