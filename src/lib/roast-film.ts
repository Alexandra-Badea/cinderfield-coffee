/*
 * "Roasted Friday", the film on the home page: five scenes from the sack to Monday's cup.
 * The frames are renders from scripts/photos/roast_day.py, in public/roast-day/{land,port}/.
 * New frames go in with the same names; raise FILM_VERSION so browsers fetch them again.
 */

export const FILM_VERSION = 1;

/** Where steam rises from, as a fraction of the frame: centre x, y, and how wide */
type Steam = { x: number; y: number; w: number; amount: number };

export type Scene = {
  key: string;
  /** how many frames: the film scrubs through them as you scroll */
  frames: number;
  /** the frame used when the film stands still (reduced motion, no script) */
  still: string;
  time: string;
  title: string;
  text: string;
  alt: string;
  steam?: { land: Steam; port: Steam };
  /** on wide screens, put the caption on the right so it doesn't cover the subject */
  captionRight?: boolean;
};

export const scenes: Scene[] = [
  {
    key: "sack",
    frames: 1,
    still: "sack",
    time: "Friday, 6:30am",
    title: "Green",
    text: "Orders closed at 2pm yesterday, so we know exactly how much to roast. It comes out of the sack green, grassy and hard as gravel.",
    alt: "An open jute sack of green coffee beans, stencilled Huila, Colombia, with a steel scoop in the beans",
  },
  {
    key: "drum",
    frames: 8,
    still: "drum-8",
    time: "7:05am",
    title: "Into the drum",
    text: "Twelve kilos at a time. The drum turns and the beans go from green to straw to cinnamon. At first crack, we start listening.",
    alt: "Inside the roaster's drum, beans tumbling as they turn brown",
  },
  {
    key: "tray",
    frames: 10,
    still: "tray-6",
    time: "7:19am",
    title: "Out to cool",
    text: "Fourteen minutes in, they drop into the tray. The arms keep them moving and the chaff lifts off. Four minutes later they're cool enough to hold.",
    alt: "Freshly roasted beans in the round cooling tray, its steel arms sweeping through them",
    steam: { land: { x: 0.5, y: 0.6, w: 0.9, amount: 1 }, port: { x: 0.5, y: 0.42, w: 0.9, amount: 1 } },
  },
  {
    key: "bench",
    frames: 2,
    still: "bench-2",
    time: "1:30pm",
    title: "Bagged by hand",
    text: "Weighed to 250g on the scale, sealed, and stamped with the day it was roasted. In the post by four.",
    alt: "The packing bench: a bag filling on the scale, and a sealed bag stamped Roasted: Friday",
  },
  {
    key: "cup",
    frames: 2,
    still: "cup-2",
    time: "Monday morning",
    title: "Your kitchen",
    text: "Three days after roasting, which is when coffee tastes sweetest. Open the bag, breathe in, put the kettle on.",
    alt: "A speckled mug of black coffee on a kitchen table in morning light, the bag of Morning Field behind it",
    steam: { land: { x: 0.26, y: 0.5, w: 0.08, amount: 0.7 }, port: { x: 0.2, y: 0.55, w: 0.1, amount: 0.7 } },
    captionRight: true,
  },
];

/** Every frame in order, with the scene it belongs to */
export const frames = scenes.flatMap((s, scene) => Array.from({ length: s.frames }, (_, i) => ({ scene, name: s.frames === 1 ? s.key : `${s.key}-${i + 1}` })));

export function frameUrl(orient: "land" | "port", name: string) {
  return `/roast-day/${orient}/${name}.webp?v=${FILM_VERSION}`;
}
