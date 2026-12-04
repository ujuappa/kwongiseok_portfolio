// MOCKUP: design 2, a top-down tile town. All art is original, drawn in code
// on a 16px tile grid (no downloaded assets). The canvas is 640×360 art pixels,
// shown at 2× on a 1280×720 page, so one art pixel is two screen pixels.
// Nothing here is text: the labels are HTML laid over the map.

export const ART_W = 640;
export const ART_H = 360;

const P = {
  outline: '#3b2b2e',
  grass: '#8fcf5b',
  tuft: '#6fb145',
  path: '#e3d5b0',
  pathD: '#c9b88c',
  plaza: '#d8cfb8',
  plazaL: '#e4dcc8',
  dirt: '#d0a46b',
  dirtD: '#b4864f',
  trunk: '#7a4a2a',
  leaf: '#4f9a3f',
  leafL: '#6cb84f',
  leafD: '#3b7a2e',
  glass: '#9bd8f2',
  lit: '#ffe08a',
  door: '#8a5430',
  cream: '#f3e6c8',
  creamD: '#d9c7a0',
  stone: '#b9c0cb',
  stoneD: '#949cab',
  red: '#d9584a',
  redD: '#a83e35',
  blue: '#5d7fb8',
  blueD: '#445f8f',
  green: '#5aa36a',
  greenD: '#3f7d4f',
  slate: '#6f7d95',
  slateD: '#55617a',
  brick: '#b4523f',
  brickD: '#8a3d2f',
  water: '#6cc3e8',
  waterL: '#a9e1f5',
  wood: '#a8693a',
  woodD: '#7d4c28',
  white: '#fffdf7',
  ink: '#2b2f3a',
  gold: '#f2c14e',
  bronze: '#c07a3a',
  purple: '#8a6bb8',
  purpleD: '#6a4f94',
  steel: '#8c94a3',
};

const out: string[] = [];
const r = (x: number, y: number, w: number, h: number, fill: string, opacity = 1) =>
  out.push(
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"${opacity < 1 ? ` fill-opacity="${opacity}"` : ''}/>`,
  );
/** A filled rectangle with a one-pixel dark outline, the tile set's main shape. */
const box = (x: number, y: number, w: number, h: number, fill: string) => {
  r(x, y, w, h, P.outline);
  r(x + 1, y + 1, w - 2, h - 2, fill);
};
const shadow = (x: number, y: number, w: number) => r(x, y, w, 3, '#2e4a1e', 0.25);

// A fixed seed, so the grass looks the same on every build.
const rand = (() => {
  let a = 7;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
})();
const ri = (n: number) => Math.floor(rand() * n);

// ---------- Ground ----------
r(0, 0, ART_W, ART_H, P.grass);
for (let i = 0; i < 320; i++) {
  const x = ri(ART_W);
  const y = ri(ART_H);
  r(x, y, 1, 2, P.tuft);
  r(x + 2, y, 1, 2, P.tuft);
  r(x + 1, y + 1, 1, 2, P.tuft);
}
for (let i = 0; i < 60; i++) {
  const x = ri(ART_W);
  const y = ri(ART_H);
  const c = [P.white, '#f7a8c4', P.gold][ri(3)];
  r(x, y, 3, 1, c);
  r(x + 1, y - 1, 1, 3, c);
  r(x + 1, y, 1, 1, '#e08a2e');
}

const road = (x: number, y: number, w: number, h: number) => {
  r(x, y, w, h, P.path);
  r(x, y, w, 1, P.pathD);
  r(x, y + h - 1, w, 1, P.pathD);
  let row = 0;
  for (let yy = y + 3; yy < y + h - 3; yy += 5, row++) {
    for (let xx = x + (row % 2 ? 2 : 6); xx < x + w - 3; xx += 8) r(xx, yy, 3, 2, P.pathD);
  }
};

// ---------- Trees ----------
const CANOPY: [number, number, number][] = [
  [0, 5, 11], [1, 3, 13], [2, 2, 14], [3, 2, 14], [4, 1, 15], [5, 1, 15], [6, 1, 15],
  [7, 1, 15], [8, 1, 15], [9, 1, 15], [10, 2, 14], [11, 2, 14], [12, 4, 12],
];
const tree = (x: number, y: number) => {
  r(x + 3, y + 17, 11, 3, '#2e4a1e', 0.25);
  box(x + 6, y + 11, 5, 8, P.trunk);
  for (const [dy, x0, x1] of CANOPY) r(x + x0, y + dy, x1 - x0, 1, P.outline);
  for (const [dy, x0, x1] of CANOPY.slice(1, -1)) {
    r(x + x0 + 1, y + dy, x1 - x0 - 2, 1, dy > 8 ? P.leafD : P.leaf);
  }
  r(x + 4, y + 3, 4, 2, P.leafL);
  r(x + 3, y + 5, 2, 2, P.leafL);
};

// ---------- Buildings ----------
const win = (x: number, y: number, lit = false) => {
  box(x, y, 8, 7, lit ? P.lit : P.glass);
  r(x + 4, y + 1, 1, 5, P.outline);
  r(x + 1, y + 3, 6, 1, P.outline);
};
const door = (x: number, y: number) => {
  box(x, y, 8, 12, P.door);
  r(x + 5, y + 6, 1, 1, P.gold);
};
interface House {
  x: number;
  y: number;
  w: number;
  h: number;
  roofH: number;
  roof: string;
  roofD: string;
  wall: string;
  wallD: string;
  /** Door center, from the left edge. */
  door?: number;
  windows?: [number, number][];
  lit?: boolean;
}
const house = (o: House) => {
  const { x, y, w, h, roofH } = o;
  shadow(x + 3, y + h, w - 3);
  box(x + 2, y + roofH - 2, w - 4, h - roofH + 2, o.wall);
  r(x + 3, y + roofH - 1, w - 6, 3, o.wallD);
  box(x, y, w, roofH, o.roof);
  for (let yy = y + 4; yy < y + roofH - 2; yy += 4) r(x + 1, yy, w - 2, 1, o.roofD);
  r(x + 1, y + roofH - 2, w - 2, 1, o.roofD);
  for (const [wx, wy] of o.windows ?? []) win(x + wx, y + wy, o.lit);
  if (o.door !== undefined) door(x + o.door - 4, y + h - 12);
};

// Tree line behind the town sign, and a few trees in the gaps.
for (let x = -6; x < ART_W; x += 13) tree(x, -8);
for (let x = 0; x < ART_W; x += 13) tree(x, 12);
for (let x = -6; x < ART_W; x += 13) tree(x, 32);
for (const [x, y] of [
  [4, 58], [104, 58], [112, 82], [204, 120], [118, 196], [478, 200], [496, 220], [626, 196],
]) tree(x, y);

// ---------- Streets ----------
road(0, 172, ART_W, 20); // main street
r(0, 340, ART_W, 14, P.dirt); // the lane along the outskirts
r(0, 340, ART_W, 1, P.dirtD);
r(0, 353, ART_W, 1, P.dirtD);
for (let x = 6; x < ART_W; x += 19) r(x + ri(6), 344 + ri(6), 2, 1, P.dirtD);

// ---------- Newsroom (top left) ----------
house({
  x: 24, y: 58, w: 80, h: 46, roofH: 22,
  roof: P.slate, roofD: P.slateD, wall: P.cream, wallD: P.creamD,
  door: 40, windows: [[10, 28], [62, 28]],
});
box(78, 54, 8, 12, P.brick); // chimney
r(80, 50, 4, 3, '#e8eef2');
r(83, 46, 5, 3, '#e8eef2');
// Bundles of papers by the door.
for (const [x, y] of [[6, 94], [12, 98]]) {
  box(x, y, 12, 8, P.white);
  r(x + 2, y + 2, 8, 1, '#9aa3b5');
  r(x + 2, y + 4, 6, 1, '#9aa3b5');
  r(x + 5, y, 1, 8, P.woodD);
}

// ---------- School (top, wide) ----------
house({
  x: 130, y: 62, w: 66, h: 86, roofH: 34,
  roof: P.brick, roofD: P.brickD, wall: '#efe1c6', wallD: P.creamD,
  door: 33, windows: [[6, 40], [18, 40], [40, 40], [52, 40], [6, 56], [18, 56], [40, 56], [52, 56]],
});
box(154, 62, 18, 20, P.cream); // bell cupola
box(152, 58, 22, 7, P.brickD);
box(160, 68, 6, 8, P.gold); // the bell
r(162, 76, 2, 2, P.bronze);

// ---------- Station (top right) ----------
r(384, 116, 256, 18, '#cfc6b3'); // platform
r(384, 116, 256, 1, '#a9a091');
r(384, 131, 256, 1, P.gold);
r(384, 133, 256, 1, '#a9a091');
for (let x = 386; x < ART_W; x += 6) r(x, 140, 3, 22, P.woodD); // sleepers
r(384, 144, 256, 2, P.steel);
r(384, 156, 256, 2, P.steel);
box(384, 139, 6, 24, P.red); // buffer stop
house({
  x: 392, y: 60, w: 76, h: 56, roofH: 24,
  roof: P.green, roofD: P.greenD, wall: P.cream, wallD: P.creamD,
  door: 38, windows: [[8, 32], [60, 32]],
});
box(424, 64, 12, 12, P.white); // clock
r(430, 66, 1, 5, P.ink);
r(430, 70, 4, 1, P.ink);
box(472, 118, 26, 11, P.ink); // departures board
for (let x = 475; x < 496; x += 4) {
  r(x, 121, 2, 1, P.gold);
  r(x, 125, 2, 1, P.gold);
}
// A train car leaving the map.
box(588, 136, 56, 26, P.blue);
r(589, 137, 54, 3, P.blueD);
for (const x of [594, 608, 622]) box(x, 142, 10, 8, P.glass);
r(589, 155, 54, 2, P.blueD);

// ---------- Cinema (bottom left) ----------
shadow(19, 242, 93);
box(18, 206, 92, 36, P.cream);
box(16, 196, 96, 12, '#b8434a');
r(17, 200, 94, 1, '#8e3038');
box(24, 210, 80, 11, P.ink); // marquee
for (let x = 26; x < 102; x += 5) {
  r(x, 211, 2, 2, P.gold);
  r(x, 218, 2, 2, P.gold);
}
box(28, 224, 12, 16, P.blue); // posters
r(31, 228, 6, 6, P.lit);
box(88, 224, 12, 16, P.gold);
r(91, 228, 6, 6, P.redD);
box(55, 226, 9, 16, '#7a2e35'); // double doors
box(63, 226, 9, 16, '#7a2e35');

// ---------- Office (bottom, next to the square) ----------
house({
  x: 144, y: 194, w: 96, h: 48, roofH: 22,
  roof: P.blue, roofD: P.blueD, wall: P.stone, wallD: P.stoneD,
  door: 48, windows: [[8, 28], [24, 28], [64, 28], [80, 28]], lit: true,
});
box(184, 210, 16, 10, P.wood); // briefcase sign
r(189, 208, 6, 2, P.outline);
r(185, 214, 14, 1, P.woodD);
box(174, 234, 6, 8, P.green); // potted plants
box(208, 234, 6, 8, P.green);

// ---------- The square (bottom center) ----------
r(300, 190, 40, 6, P.path);
box(260, 194, 120, 124, P.plaza);
for (let y = 196; y < 316; y += 8) for (let x = 262; x < 378; x += 8) r(x + 1, y + 1, 6, 6, P.plazaL);
for (const [x, y] of [[260, 194], [377, 194], [260, 315], [377, 315]]) r(x, y, 3, 3, P.grass);
box(298, 222, 44, 34, P.stone); // fountain
box(302, 226, 36, 26, P.water);
r(306, 230, 8, 1, P.waterL);
r(326, 246, 8, 1, P.waterL);
box(316, 232, 8, 10, P.stone);
r(318, 229, 4, 3, P.waterL);
box(272, 290, 22, 6, P.wood); // benches
box(346, 290, 22, 6, P.wood);
for (const x of [268, 368]) {
  r(x + 2, 206, 2, 14, P.ink); // lamps
  box(x, 200, 6, 7, P.gold);
}
r(312, 318, 16, 22, P.path); // path down to the lane

// ---------- Clock tower (bottom) ----------
shadow(423, 244, 50);
box(420, 218, 52, 26, P.stone);
r(421, 219, 50, 2, P.stoneD);
door(442, 232);
box(430, 200, 32, 22, P.stone);
box(428, 194, 36, 8, P.slate);
box(437, 203, 18, 16, P.white);
r(446, 205, 1, 7, P.ink);
r(446, 211, 5, 1, P.ink);
r(424, 222, 4, 6, P.red); // the bronze medal: third place
box(422, 227, 8, 8, P.bronze);

// ---------- Market (bottom right) ----------
for (const [i, sx] of [524, 560, 596].entries()) {
  shadow(sx + 2, 242, 33);
  r(sx + 2, 213, 2, 14, P.woodD);
  r(sx + 30, 213, 2, 14, P.woodD);
  box(sx, 226, 34, 16, P.wood);
  r(sx + 1, 229, 32, 1, P.woodD);
  box(sx, 200, 34, 14, P.red);
  for (let s = 0; s < 8; s++) if (s % 2) r(sx + 1 + s * 4, 201, 4, 12, P.white);
  if (i === 0) {
    box(sx + 5, 218, 9, 9, P.white); // loose sheets
    box(sx + 11, 220, 9, 8, P.white);
    r(sx + 13, 222, 5, 1, '#9aa3b5');
  } else if (i === 1) {
    box(sx + 9, 215, 16, 12, P.stone); // the machine
    r(sx + 12, 218, 3, 3, '#7ee08a');
    r(sx + 18, 218, 4, 1, P.ink);
    r(sx + 18, 221, 4, 1, P.ink);
  } else {
    box(sx + 4, 219, 8, 9, P.blue); // insight cards
    box(sx + 13, 219, 8, 9, P.gold);
    box(sx + 22, 219, 8, 9, P.green);
  }
}

// ---------- Outskirts, along the lane ----------
export const OUTSKIRT_X = { library: 6, garden: 108, house: 210, forge: 332, mailbox: 434, lot: 536 } as const;
{
  const { library, garden, house: ph, forge, mailbox, lot } = OUTSKIRT_X;
  box(library, 322, 24, 10, P.purple);
  r(library + 1, 326, 22, 1, P.purpleD);
  box(library + 1, 331, 22, 12, P.cream);
  box(library + 9, 333, 7, 8, P.red); // a book over the door
  r(library + 12, 334, 1, 6, P.white);

  for (let x = garden; x <= garden + 24; x += 4) r(x, 326, 2, 16, P.woodD); // fence
  r(garden, 329, 26, 1, P.woodD);
  r(garden + 2, 331, 22, 10, P.dirt);
  for (let x = garden + 4; x < garden + 22; x += 5) {
    r(x, 333, 2, 3, P.leaf);
    r(x - 1, 333, 1, 1, P.leafL);
    r(x, 337, 2, 3, P.leaf);
  }

  // The pixel house: chunkier than the rest on purpose.
  box(ph, 322, 22, 10, P.red);
  r(ph + 2, 324, 4, 4, P.redD);
  r(ph + 10, 324, 4, 4, P.redD);
  box(ph + 1, 331, 20, 12, P.cream);
  r(ph + 8, 335, 6, 8, P.door);

  box(forge, 324, 24, 9, '#5b5f6b');
  box(forge + 1, 332, 22, 11, '#7b808c');
  r(forge + 8, 335, 8, 6, '#ff9a3c');
  r(forge + 10, 337, 4, 3, P.gold);
  box(forge + 17, 318, 6, 8, '#5b5f6b');

  r(mailbox + 10, 330, 2, 12, P.woodD);
  box(mailbox + 5, 322, 13, 10, P.red);
  r(mailbox + 7, 326, 9, 1, P.redD);
  r(mailbox + 17, 320, 2, 6, P.gold);

  box(lot, 326, 26, 16, P.dirt);
  for (let x = lot + 3; x < lot + 24; x += 6) r(x, 332, 3, 1, P.dirtD);
  r(lot + 12, 318, 2, 12, P.woodD);
  box(lot + 5, 316, 16, 7, P.white);
}

export const ART = out.join('');
