// UI kit sprite specs. Every value is copied from the mockups in design/screens/.
// Sizes are in design px (the 390x844 artboard). bake.mjs renders each one at 3x.
//
// A spec:
//   name     sprite file name (no extension)
//   w, h     element size in design px (border box)
//   style    CSS for the element (box-shadow goes in `shadows`, not here)
//   shadows  [{x, y, blur, spread, color, inset}]; outer ones widen the sprite's margins
//   inner    optional HTML placed inside the element
//   slice    9-slice borders in design px, measured from the element's edges
//            (bake.mjs adds the shadow margins). Omit for a plain (non-sliced) sprite.
//   out      optional path under Client/Assets: the PNG goes there instead of the kit folder,
//            with no manifest entry (board obstacles the game loads from Resources).

export const NAVY = '#17325C';

const GLOSS = (alpha = 0.75, height = '30%', inset = '8%', top = 3) =>
  `<div style="position:absolute;left:${inset};right:${inset};top:${top}px;height:${height};border-radius:999px;` +
  `background:linear-gradient(180deg,rgba(255,255,255,${alpha}),rgba(255,255,255,0))"></div>`;

// Vertical slices: keep almost all of the height in the top/bottom borders so the vertical
// gradient is preserved; only a 2px band in the middle stretches.
const vslice = (h) => { const t = Math.floor(h / 2) - 1; return { t, b: h - t - 2 }; };

// Glossy "chunky" button bodies (design/art/STYLE.md, "Buttons" and "States"): no outline,
// a vertical gradient face, a white top rim, a gloss band, a darker inner bottom, a solid edge
// below in a darker shade of the button's own colour, and a soft navy contact shadow.
// `edge` is also the label shadow colour (KitFactory.ButtonEdge). Grey is the disabled set.
const BUTTON_COLORS = {
  green:  { grad: ['#7CF06A', '#3DDC6A', '#2BBF55'], inset: '#23A247', edge: '#1C9A44', gloss: 0.7 },
  yellow: { grad: ['#FFE98A', '#FFC83D', '#F2A500'], inset: '#D48A00', edge: '#C07800', gloss: 0.7 },
  red:    { grad: ['#FFA8A0', '#FF6F6F', '#E9505E'], inset: '#C83A4C', edge: '#B02E42', gloss: 0.7 },
  purple: { grad: ['#C3A2FF', '#9566EC', '#7446D6'], inset: '#5E33B8', edge: '#4E28A0', gloss: 0.7 },
  blue:   { grad: ['#8FD8FF', '#3FB2F0', '#2392D6'], inset: '#1A78B5', edge: '#13659C', gloss: 0.7 },
  grey:   { grad: ['#E4EAF1', '#C9D3DE', '#AEBBCA'], inset: '#97A6B8', edge: '#7F8EA1', gloss: 0.5 },
};

const BUTTON_SIZES = {
  // big: Play / Continue / boosters / Postcards. medium: moves card, result chips, Back, Give up.
  big:    { h: 78, r: 22, rim: 3, inset: 8, edge: 12, soft: { y: 18, blur: 16, a: 0.35 } },
  medium: { h: 56, r: 18, rim: 2, inset: 6, edge: 8,  soft: { y: 12, blur: 10, a: 0.25 } },
};

// Pressed: the face sinks (KitButtonPress moves it down by edge - 3), leaving a 3px edge and a
// tight shadow. The resting contact shadow stays in the list, invisible, so the pressed sprite
// has the same margins as the resting one and can be swapped in place.
function button(color, size, pressed = false) {
  const c = BUTTON_COLORS[color], s = BUTTON_SIZES[size];
  const restShadow = { x: 0, y: s.soft.y, blur: s.soft.blur };
  const shadows = [
    { inset: true, x: 0, y: s.rim, blur: 0, color: 'rgba(255,255,255,0.55)' },
    { inset: true, x: 0, y: -(pressed ? 5 : s.inset), blur: 0, color: c.inset },
    { x: 0, y: pressed ? 3 : s.edge, blur: 0, color: c.edge },
    pressed
      ? { x: 0, y: 5, blur: 6, spread: -1, color: 'rgba(23,50,92,0.2)' }
      : { ...restShadow, color: `rgba(23,50,92,${s.soft.a})` },
  ];
  if (pressed) shadows.push({ ...restShadow, color: 'rgba(0,0,0,0)' });
  return {
    name: `btn_${size}_${color}${pressed ? '_pressed' : ''}`,
    w: 100, h: s.h,
    style: `border-radius:${s.r}px;` +
      `background:linear-gradient(180deg,${c.grad[0]} 0%,${c.grad[1]} 55%,${c.grad[2]} 100%)`,
    shadows,
    inner: GLOSS(c.gloss, '34%', '7%', 4),
    slice: { l: s.r + 4, r: s.r + 4, ...vslice(s.h) },
  };
}

const PRESSABLE = ['green', 'yellow', 'red', 'purple', 'blue'];

// ─── Board obstacles (STYLE §6): chunky 3D cartoon toys, never realistic ───────────────────
// Padlock with chains crossing behind it in an X, one drawing per state (4, 3, 2, 1 arms of
// chain left; the padlock is identical in all). 120 design px = 360 px, on transparent.
const CHAIN_ARMS = { tl: [-1, -1], tr: [1, -1], br: [1, 1], bl: [-1, 1] };

function chainLink(cx, cy, angle, ring) {
  const t = `translate(${cx.toFixed(1)} ${cy.toFixed(1)}) rotate(${angle})`;
  if (!ring) // edge-on link: a short rounded bar
    return `<g transform="${t}"><rect x="-11" y="-4" width="22" height="8" rx="4" fill="url(#linkSide)" stroke="${NAVY}" stroke-width="2.4"/>` +
      `<rect x="-7" y="-2.4" width="12" height="1.6" rx="0.8" fill="#FFFFFF" opacity="0.8"/></g>`;
  // face-on link: an oval ring, navy on both edges, shaded underneath, a small highlight
  return `<g transform="${t}">` +
    `<rect x="-13" y="-8.5" width="26" height="17" rx="8.5" fill="none" stroke="${NAVY}" stroke-width="9"/>` +
    `<rect x="-13" y="-8.5" width="26" height="17" rx="8.5" fill="none" stroke="#9AACC0" stroke-width="4.6"/>` +
    `<path d="M-8 -8.5 H8 A8.5 8.5 0 0 1 16.5 0" fill="none" stroke="#C9D3DE" stroke-width="3" stroke-linecap="round" transform="translate(0 0.4)"/>` +
    `<path d="M-6 -8.6 H2" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" opacity="0.9"/></g>`;
}

function chainArm([dx, dy]) {
  const angle = dx * dy > 0 ? 45 : -45;
  const at = (d) => [60 + dx * d / Math.SQRT2, 62 + dy * d / Math.SQRT2];
  return [[24, true], [39, false], [54, true]].reverse()
    .map(([d, ring]) => chainLink(...at(d), angle, ring)).join('');
}

const PADLOCK = `
  <ellipse cx="60" cy="93" rx="23" ry="4.5" fill="rgba(23,50,92,0.28)" filter="url(#soft)"/>
  <path d="M47.5 58 V46 a12.5 12.5 0 0 1 25 0 V58" fill="none" stroke="${NAVY}" stroke-width="13" stroke-linecap="round"/>
  <path d="M47.5 58 V46 a12.5 12.5 0 0 1 25 0 V58" fill="none" stroke="url(#shackle)" stroke-width="7" stroke-linecap="round"/>
  <path d="M46 47 a13 13 0 0 1 9 -12" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
  <g clip-path="url(#bodyClip)">
    <rect x="37" y="53" width="46" height="38" fill="url(#gold)"/>
    <rect x="37" y="83" width="46" height="8" fill="#D48A00"/>
    <rect x="37" y="53" width="46" height="2.5" fill="rgba(255,255,255,0.6)"/>
    <rect x="42" y="57" width="36" height="10" rx="5" fill="url(#gloss)"/>
  </g>
  <rect x="37" y="53" width="46" height="38" rx="11" fill="none" stroke="${NAVY}" stroke-width="3.2"/>
  <circle cx="60" cy="70" r="4.6" fill="${NAVY}"/>
  <path d="M57.8 72 L56.6 80.5 Q60 82 63.4 80.5 L62.2 72 Z" fill="${NAVY}"/>`;

function padlockChains(arms, out) {
  const defs = `<defs>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE98A"/><stop offset="0.55" stop-color="#FFC83D"/><stop offset="1" stop-color="#F2A500"/></linearGradient>
    <linearGradient id="shackle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF3C2"/><stop offset="1" stop-color="#E8A300"/></linearGradient>
    <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.75"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
    <linearGradient id="linkSide" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DDE5EE"/><stop offset="1" stop-color="#9AACC0"/></linearGradient>
    <clipPath id="bodyClip"><rect x="37" y="53" width="46" height="38" rx="11"/></clipPath>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>
  </defs>`;
  return {
    name: out.split('/').pop().replace('.png', ''), w: 120, h: 120, style: '', out,
    inner: `<svg width="120" height="120" viewBox="0 0 120 120" style="display:block">${defs}` +
      arms.map((a) => chainArm(CHAIN_ARMS[a])).join('') + PADLOCK + '</svg>',
  };
}

// Ice over a frozen tile: a bevelled, glassy slab, at most 75% opaque so the picture shows
// through; stretched over the tile by IceOverlayController. 96 design px = 288 px.
const ICE_TILE = {
  name: 'ice_overlay', w: 96, h: 96, out: 'Resources/Images/Effects/ice_overlay.png',
  style: 'border-radius:10px;opacity:0.75;' +
    'background:linear-gradient(160deg,rgba(225,245,255,0.95),rgba(143,216,255,0.8))',
  shadows: [
    { inset: true, x: 3, y: 4, blur: 0, color: 'rgba(255,255,255,0.9)' },
    { inset: true, x: -3, y: -5, blur: 0, color: 'rgba(47,164,231,0.55)' },
  ],
  inner: `<div style="position:absolute;left:12%;top:9%;width:46%;height:13%;border-radius:99px;transform:rotate(-12deg);` +
    `background:linear-gradient(180deg,rgba(255,255,255,0.85),rgba(255,255,255,0))"></div>` +
    `<svg width="96" height="96" viewBox="0 0 96 96" style="position:absolute;left:0;top:0">` +
    `<path d="M62 30 L54 46 L60 52 L50 70" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>` +
    `<path d="M54 46 L44 50" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" opacity="0.8"/>` +
    `<path d="M20 74 L30 66" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round" opacity="0.7"/></svg>`,
};

function tab(color, edge) {
  const c = BUTTON_COLORS[color];
  return {
    name: `tab_${color}`, w: 80, h: 44,
    style: `border-radius:22px;` +
      `background:linear-gradient(180deg,${c.grad[0]} 0%,${c.grad[1]} 55%,${c.grad[2]} 100%)`,
    shadows: [
      { inset: true, x: 0, y: 2, blur: 0, color: 'rgba(255,255,255,0.55)' },
      { inset: true, x: 0, y: -5, blur: 0, color: c.inset },
      { x: 0, y: edge, blur: 0, color: c.edge },
    ],
    inner: GLOSS(0.7, '30%', '10%', 3),
    slice: { l: 22, r: 22, ...vslice(44) },
  };
}

// Sunken parts (STYLE §2 Sunken parts): no edge below, a dark inner shadow along the top.
const SUNKEN = (alpha, y = 3) => ({ inset: true, x: 0, y, blur: 0, color: `rgba(23,50,92,${alpha})` });

// Pill with a navy border (tags, badges, map tabs, "Tap anywhere to start").
// Raised outlined pill (STYLE §2 Containers): navy extrusion 4, a 3px inner bottom in a darker
// shade of the fill, a soft gloss band.
function outlinedPill(name, bg, shade) {
  return {
    name, w: 60, h: 28,
    style: `border:3px solid ${NAVY};border-radius:14px;background:${bg}`,
    shadows: [
      { inset: true, x: 0, y: -3, blur: 0, color: shade },
      { x: 0, y: 4, blur: 0, color: NAVY },
    ],
    inner: GLOSS(0.5, '35%', '12%', 2),
    slice: { l: 14, r: 14, t: 13, b: 13 },
  };
}

// A small raised disc (badges, coin, icon disc) drawn wholly inside its box, because these
// sprites are placed at a fixed size (KitFactory.Icon, plain Images) without shadow margins:
// a navy base `edge` px lower, and the outlined face on top of it.
function raisedDisc(name, size, edge, face, shade, inner = '', gloss = 0.6) {
  const box = `position:absolute;left:${edge / 2}px;right:${edge / 2}px;border-radius:50%`;
  return {
    name, w: size, h: size, style: 'background:transparent',
    inner: `<div style="${box};top:${edge}px;bottom:0;background:${NAVY}"></div>` +
      `<div style="${box};top:0;bottom:${edge}px;box-sizing:border-box;border:3px solid ${NAVY};background:${face};` +
      `box-shadow:inset 0 -3px 0 ${shade};overflow:hidden;display:flex;align-items:center;justify-content:center">` +
      (gloss ? GLOSS(gloss, '35%', '20%', 1) : '') + inner + '</div>',
  };
}

// Icons: SVG markup from the mockups, rendered at `size` design px (bigger than shown, so
// they stay sharp when scaled down). Single-colour ones are drawn white and tinted in Unity.
function icon(name, viewBox, body, size = 48) {
  return {
    name: `icon_${name}`, w: size, h: size, style: '',
    inner: `<svg width="${size}" height="${size}" viewBox="${viewBox}" style="display:block">${body}</svg>`,
  };
}

// A shaded icon shape (STYLE §3): the fill, a darker band over the lower 35% of its box and a
// white 80% highlight spot at the top left (both clipped to the shape), then the navy outline.
// `el` is a bare element such as '<path d="..."/>'; box = [x, y, w, h]; spot = [cx, cy, rx, ry].
let shapeId = 0;
function shaded(el, fill, shade, box, spot, sw = 2, transform = '') {
  const id = `s${shapeId++}`;
  const at = (attrs) => el.replace(/\/>$/, ` ${attrs}/>`);
  const [x, y, w, h] = box;
  return `<g${transform ? ` transform="${transform}"` : ''}>` +
    `<clipPath id="${id}">${el}</clipPath>` +
    at(`fill="${fill}"`) +
    `<g clip-path="url(#${id})"><rect x="${x - 1}" y="${y + h * 0.65}" width="${w + 2}" height="${h}" fill="${shade}"/>` +
    (spot ? `<ellipse cx="${spot[0]}" cy="${spot[1]}" rx="${spot[2]}" ry="${spot[3]}" fill="#FFFFFF" fill-opacity="0.8"/>` : '') +
    '</g>' +
    at(`fill="none" stroke="${NAVY}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round"`) + '</g>';
}

export const SPRITES = [
  padlockChains(['tl', 'tr', 'br', 'bl'], 'Resources/Images/chains.png'),
  padlockChains(['tr', 'br', 'bl'], 'Resources/Images/chains_3.png'),
  padlockChains(['br', 'bl'], 'Resources/Images/chains_2.png'),
  padlockChains(['br'], 'Resources/Images/chains_1.png'),
  ICE_TILE,
  // The game board's well, sunken into the card: only the inner shadow, drawn over the tiles
  // (GameHudBuilder), so the tiles sit pressed into the frame. Transparent in the middle.
  {
    name: 'board_well', w: 60, h: 60,
    style: 'border-radius:6px;background:transparent',
    shadows: [
      { inset: true, x: 0, y: 4, blur: 8, color: 'rgba(0,0,0,0.7)' },
      { inset: true, x: 0, y: -1, blur: 0, color: 'rgba(255,255,255,0.08)' },
    ],
    slice: { l: 16, r: 16, t: 16, b: 16 },
  },
  // Bevel over each puzzle tile (BoardView/TileBevel): a light top edge, a darker bottom edge
  // and a dark hairline, so tiles read as blocks with seams between them.
  {
    name: 'tile_bevel', w: 30, h: 30,
    style: 'background:transparent',
    shadows: [
      { inset: true, x: 0, y: 0, blur: 0, spread: 1, color: 'rgba(13,15,18,0.3)' },
      { inset: true, x: 0, y: 2, blur: 0, color: 'rgba(255,255,255,0.25)' },
      { inset: true, x: 0, y: -3, blur: 0, color: 'rgba(23,50,92,0.25)' },
    ],
    slice: { l: 6, r: 6, t: 6, b: 6 },
  },

  ...PRESSABLE.flatMap((c) => ['big', 'medium'].flatMap((z) => [button(c, z), button(c, z, true)])),
  button('grey', 'big'), button('grey', 'medium'),

  // White card: board frame (G2), streak card (G3), postcard grid (G5).
  {
    name: 'card_white', w: 120, h: 120,
    style: `border:4px solid ${NAVY};border-radius:24px;background:linear-gradient(180deg,#FFFFFF,#F2F6FB)`,
    shadows: [
      { inset: true, x: 0, y: -8, blur: 0, color: '#D6E1EE' },
      { x: 0, y: 10, blur: 0, color: NAVY },
      { x: 0, y: 22, blur: 26, color: 'rgba(23,50,92,0.4)' },
    ],
    slice: { l: 28, r: 28, t: 28, b: 28 },
  },
  // Navy panel: next-map progress bar (G5).
  {
    name: 'panel_navy', w: 120, h: 82,
    style: `border:4px solid ${NAVY};border-radius:22px;background:linear-gradient(180deg,#22447A,${NAVY})`,
    shadows: [
      { inset: true, x: 0, y: 2, blur: 0, color: 'rgba(255,255,255,0.15)' },
      { x: 0, y: 8, blur: 0, color: '#0E2240' },
      { x: 0, y: 16, blur: 20, color: 'rgba(23,50,92,0.35)' },
    ],
    slice: { l: 26, r: 26, t: 26, b: 26 },
  },
  // Plain white pill with soft shadow: coins / map pills (G1), level pill (G2).
  {
    name: 'pill_white', w: 80, h: 40,
    style: 'border-radius:20px;background:linear-gradient(180deg,#FFFFFF,#EEF3F8)',
    shadows: [
      { inset: true, x: 0, y: -3, blur: 0, color: '#DCE4EE' },
      { x: 0, y: 3, blur: 0, color: '#B9C8D8' },
      { x: 0, y: 6, blur: 10, color: 'rgba(23,50,92,0.2)' },
    ],
    slice: { l: 20, r: 20, t: 19, b: 19 },
  },
  outlinedPill('pill_outlined_white_drop', '#FFFFFF', '#DCE4EE'),
  outlinedPill('pill_outlined_white', '#FFFFFF', '#DCE4EE'),
  outlinedPill('pill_outlined_red', '#FF6F6F', '#C83A4C'),
  outlinedPill('pill_outlined_green', '#3DDC6A', '#23A247'),
  outlinedPill('pill_outlined_yellow', '#FFC83D', '#D48A00'),
  // Locked map tabs and the locked booster badge: a sunken grey pill.
  {
    name: 'pill_sunken', w: 60, h: 28,
    style: 'border-radius:14px;background:#C9D3DE',
    shadows: [SUNKEN(0.25)],
    slice: { l: 14, r: 14, t: 13, b: 13 },
  },
  // Information chips (coins earned, moves to spare, +1000 coins): a white plaque with a navy
  // outline, never a button body (STYLE §2 height rule).
  {
    name: 'plaque_white', w: 80, h: 48,
    style: `border:3px solid ${NAVY};border-radius:16px;background:linear-gradient(180deg,#FFFFFF,#F2F6FB)`,
    shadows: [
      { inset: true, x: 0, y: -3, blur: 0, color: '#DCE4EE' },
      { x: 0, y: 4, blur: 0, color: NAVY },
    ],
    inner: GLOSS(0.5, '35%', '8%', 3),
    slice: { l: 18, r: 18, ...vslice(48) },
  },

  // Round icon holder on booster buttons (G2).
  raisedDisc('circle_icon_cream', 40, 3, 'radial-gradient(circle at 40% 35%,#FFFFFF 0 45%,#FFF4D0 100%)', '#F2D98A', '', 0.5),
  // One split-flap letter tile (G1 departures board). The letter is TMP text on top.
  {
    name: 'flap_tile', w: 11, h: 20,
    style: 'border-radius:2px;background:linear-gradient(180deg,#2C2F36 0 50%,#1E2025 50% 100%)',
    inner: '<div style="position:absolute;left:0;right:0;top:10px;height:1px;background:#050506"></div>',
  },
  // The departures board's bigger tile (main menu rows).
  {
    name: 'flap_tile_big', w: 19, h: 30,
    style: 'border-radius:3px;background:linear-gradient(180deg,#2C2F36 0 50%,#1E2025 50% 100%)',
    inner: '<div style="position:absolute;left:0;right:0;top:15px;height:1px;background:#050506"></div>',
  },

  // Full-screen tint over the map art, stretched to the screen (vertical gradient only).
  // In game (G2, G2a).
  {
    name: 'overlay_play', w: 8, h: 211,
    style: 'background:linear-gradient(180deg,rgba(160,215,255,0.55) 0%,rgba(160,215,255,0.15) 40%,rgba(10,30,60,0.3) 100%)',
  },

  // Streak intro (G2a): tilted red ribbon across the screen. Stretched horizontally only.
  {
    name: 'ribbon_red', w: 120, h: 160,
    style: `border-top:4px solid ${NAVY};border-bottom:4px solid ${NAVY};` +
      'background:linear-gradient(180deg,#FF9A6B 0%,#FF6F6F 55%,#E9505E 100%)',
    shadows: [
      { inset: true, x: 0, y: -8, blur: 0, color: '#C83A4C' },
      { x: 0, y: 8, blur: 0, color: NAVY },
      { x: 0, y: 18, blur: 30, color: 'rgba(0,0,0,0.45)' },
    ],
    inner: GLOSS(0.55, '22%', '0%'),
    slice: { l: 2, r: 2, ...vslice(160) },
  },
  // Earned streak reward (G2a): glowing gold coin-button; icon, "+20" and check badge on top.
  {
    name: 'reward_gold', w: 62, h: 62,
    style: `border-radius:50%;border:4px solid ${NAVY};` +
      'background:linear-gradient(180deg,#FFE98A 0%,#FFC83D 55%,#F2A500 100%)',
    shadows: [
      { inset: true, x: 0, y: -6, blur: 0, color: '#D48A00' },
      { x: 0, y: 5, blur: 0, color: NAVY },
      { x: 0, y: 0, blur: 20, spread: 6, color: 'rgba(255,233,138,0.8)' },
    ],
    inner: GLOSS(0.8, '30%', '14%'),
  },
  // Locked streak reward (G2a): dashed ring on a dim disc; lock icon on top.
  {
    name: 'reward_locked', w: 62, h: 62,
    style: 'border-radius:50%;border:3px dashed rgba(255,255,255,0.9);background:rgba(23,50,92,0.35)',
    shadows: [SUNKEN(0.2)],
  },
  // Green check badge on an earned reward (G2a).
  raisedDisc('badge_check', 24, 2, '#3DDC6A', '#23A247',
    '<svg width="11" height="11" viewBox="0 0 24 24" style="display:block;position:relative"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>'),
  // Reward token flying from the ribbon to its booster / the moves card (G2a).
  {
    name: 'token_gold', w: 34, h: 34,
    style: `border-radius:50%;border:3px solid ${NAVY};background:#FFC83D`,
    shadows: [{ x: 0, y: 0, blur: 16, spread: 6, color: 'rgba(255,233,138,0.85)' }],
  },

  // ── Departures (G1/G4) ──
  {
    name: 'overlay_menu', w: 8, h: 211,
    style: 'background:linear-gradient(180deg,rgba(160,215,255,0.55) 0%,rgba(160,215,255,0.1) 35%,rgba(160,215,255,0) 60%,rgba(10,30,60,0.25) 100%)',
  },
  // Brushed-metal board frame, and the black face inside it.
  {
    name: 'board_frame', w: 80, h: 80,
    style: 'border-radius:12px;background:linear-gradient(180deg,#E3E7EC 0%,#B7BEC8 50%,#9AA2AD 100%)',
    shadows: [
      { inset: true, x: 0, y: 1, blur: 0, color: '#FFFFFF' },
      { x: 0, y: 14, blur: 30, color: 'rgba(23,50,92,0.4)' },
    ],
    slice: { l: 14, r: 14, t: 14, b: 14 },
  },
  {
    name: 'board_face', w: 40, h: 40,
    style: 'border-radius:7px;background:#0D0F12',
    shadows: [{ inset: true, x: 0, y: 2, blur: 6, color: 'rgba(0,0,0,0.8)' }],
    slice: { l: 10, r: 10, t: 10, b: 10 },
  },
  { name: 'board_row', w: 20, h: 26, style: 'border-radius:3px;background:#16181C', slice: { l: 4, r: 4, t: 4, b: 4 } },
  // The two rods the board hangs from.
  { name: 'board_hanger', w: 6, h: 30, style: 'border-radius:2px;background:linear-gradient(90deg,#8E959F,#DDE1E7,#8E959F)' },
  // Status dots on the rows, and the landing lights. Each set shares its margins (a clear
  // shadow pads the plain ones) so the view can swap sprites on one Image.
  ...[['dot_green', '#4BE36A', 6], ['dot_yellow', '#FFC83D', 8], ['dot_grey', '#3A3E46', 0]].map(([name, c, glow]) => ({
    name, w: 8, h: 8, style: `border-radius:50%;background:${c}`,
    shadows: [{ x: 0, y: 0, blur: 8, color: 'rgba(0,0,0,0)' }, ...(glow ? [{ x: 0, y: 0, blur: glow, color: c }] : [])],
  })),
  {
    name: 'light_on', w: 14, h: 14,
    style: 'border-radius:50%;background:radial-gradient(circle at 35% 35%,#B8FFC4,#4BE36A 55%)',
    shadows: [{ x: 0, y: 0, blur: 8, color: '#4BE36A' }],
  },
  {
    name: 'light_off', w: 14, h: 14, style: 'border-radius:50%;background:radial-gradient(circle at 35% 35%,#4A4F58,#24272D 60%)',
    shadows: [{ x: 0, y: 0, blur: 8, color: 'rgba(0,0,0,0)' }],
  },
  // Red count badge (new postcards).
  raisedDisc('badge_red', 26, 2, '#FF6F6F', '#C83A4C'),

  // ── Postcards collection (G5) ──
  // Small postcard in the grid (collected), and the dashed next-stop / locked slots.
  {
    name: 'card_mini', w: 60, h: 60,
    style: `border:3px solid ${NAVY};border-radius:10px;background:#FFFFFF`,
    shadows: [
      { inset: true, x: 0, y: -3, blur: 0, color: '#E3ECF5' },
      { x: 0, y: 5, blur: 0, color: NAVY },
    ],
    slice: { l: 13, r: 13, t: 13, b: 13 },
  },
  ...[['card_dashed_red', '#FF6F6F', '#FFF1EF'], ['card_dashed_grey', '#B9C8D8', '#F3F7FB']].map(([name, line, bg]) => ({
    name, w: 104, h: 96,
    style: `border:3px dashed ${line};border-radius:10px;background:${bg}`,
    shadows: [SUNKEN(0.08)],
    slice: { l: 14, r: 14, t: 14, b: 14 },
  })),
  ...[['stamp_mini_red', '#FF6F6F'], ['stamp_mini_blue', '#3FB2F0']].map(([name, bg]) => ({
    name, w: 16, h: 18,
    style: `background:${bg};border:2px dashed #FFFFFF`,
    shadows: [{ x: 0, y: 0, blur: 0, spread: 2, color: NAVY }],
  })),
  // Map tabs (STYLE §2 Tabs): tappable, so raised style C bodies with no outline. Selected is
  // yellow with a deeper edge; unlocked tabs alternate blue and purple. Locked: pill_sunken.
  tab('yellow', 6), tab('blue', 4), tab('purple', 4),
  // Next-map panel: yellow tile with a white rim, and the progress bar.
  {
    name: 'tile_yellow', w: 48, h: 48,
    style: 'border:3px solid #FFFFFF;border-radius:14px;background:linear-gradient(180deg,#FFE98A 0%,#FFC83D 55%,#F2A500 100%)',
    shadows: [
      { inset: true, x: 0, y: -4, blur: 0, color: '#D48A00' },
      { x: 0, y: 4, blur: 0, color: '#C07800' },
    ],
    inner: GLOSS(0.7, '30%', '12%', 2),
  },
  {
    name: 'progress_track', w: 40, h: 16,
    style: 'border:3px solid #FFFFFF;border-radius:999px;background:#2A4A7A',
    shadows: [{ inset: true, x: 0, y: 3, blur: 0, color: 'rgba(0,0,0,0.35)' }],
    slice: { l: 8, r: 8, ...vslice(16) },
  },
  {
    name: 'progress_fill', w: 20, h: 10,
    style: 'border-radius:999px;background:linear-gradient(180deg,#7CF06A,#3DDC6A 60%,#2BBF55)',
    inner: GLOSS(0.6, '40%', '6%', 1),
    slice: { l: 5, r: 5, ...vslice(10) },
  },

  // ── Postcard collected (G3) ──
  // Slowly turning light rays behind the screen (900px across in the mockup; drawn scaled up).
  {
    name: 'sunburst', w: 450, h: 450,
    style: 'border-radius:50%;background:repeating-conic-gradient(from 0deg,rgba(255,255,255,0.16) 0deg 9deg,rgba(255,255,255,0) 9deg 18deg)',
  },
  // The postcard: white card, smaller radius than card_white, no inner bottom edge.
  {
    name: 'card_postcard', w: 120, h: 120,
    style: `border:4px solid ${NAVY};border-radius:16px;background:#FFFFFF`,
    shadows: [
      { x: 0, y: 8, blur: 0, color: NAVY },
      { x: 0, y: 20, blur: 26, color: 'rgba(23,50,92,0.4)' },
    ],
    slice: { l: 20, r: 20, t: 20, b: 20 },
  },
  // Rounded-rect stencil for clipping the postcard photo to the card's inner corners.
  {
    name: 'mask_round12', w: 40, h: 40,
    style: 'border-radius:12px;background:#FFFFFF',
    slice: { l: 13, r: 13, t: 13, b: 13 },
  },
  // Postage stamp: red, white perforation-dashes, navy outline.
  {
    name: 'stamp_red', w: 52, h: 60,
    style: 'background:#FF6F6F;border:3px dashed #FFFFFF',
    shadows: [{ x: 0, y: 0, blur: 0, spread: 3, color: NAVY }],
  },
  // Round postmark ("LEVEL 27" on top).
  {
    name: 'postmark', w: 50, h: 50,
    style: 'border-radius:50%;border:2px solid rgba(23,50,92,0.6)',
  },
  // Streak card nodes (G3): earned (no glow), newly unlocked (glow + rays), locked (light).
  {
    name: 'reward_gold_small', w: 54, h: 54,
    style: `border-radius:50%;border:4px solid ${NAVY};background:linear-gradient(180deg,#FFE98A 0%,#FFC83D 55%,#F2A500 100%)`,
    shadows: [
      { inset: true, x: 0, y: -5, blur: 0, color: '#D48A00' },
      { x: 0, y: 4, blur: 0, color: NAVY },
    ],
  },
  {
    name: 'reward_gold_glow', w: 54, h: 54,
    style: `border-radius:50%;border:4px solid ${NAVY};background:linear-gradient(180deg,#FFE98A 0%,#FFC83D 55%,#F2A500 100%)`,
    shadows: [
      { inset: true, x: 0, y: -5, blur: 0, color: '#D48A00' },
      { x: 0, y: 4, blur: 0, color: NAVY },
      { x: 0, y: 0, blur: 22, spread: 8, color: 'rgba(255,233,138,0.9)' },
    ],
  },
  {
    name: 'reward_locked_light', w: 54, h: 54,
    style: 'border-radius:50%;border:3px dashed #9AACC0;background:#EEF3F8',
    shadows: [SUNKEN(0.2)],
  },
  {
    name: 'rays_gold', w: 98, h: 98,
    style: 'border-radius:50%;background:repeating-conic-gradient(from 0deg,rgba(255,200,61,0.75) 0deg 10deg,rgba(255,200,61,0) 10deg 24deg)',
  },
  // Connector between streak nodes: grey until reached, then green.
  ...[['bar_grey', '#DCE4EE'], ['bar_green', '#3DDC6A']].map(([name, bg]) => ({
    name, w: 40, h: 8,
    style: `border-radius:999px;border:2px solid ${NAVY};background:${bg}`,
    shadows: name === 'bar_grey' ? [SUNKEN(0.2, 2)] : [],
    slice: { l: 4, r: 4, t: 3, b: 3 },
  })),
  // Coin with a navy rim (coins chip, G3).
  raisedDisc('coin_outlined', 28, 2, 'radial-gradient(circle at 40% 35%,#FFFFFF 0 15%,#FFC83D 45%,#F0A400 100%)', '#D48A00', '', 0),

  icon('map', '0 0 24 24',
    shaded('<path d="M2.5 5.5l6-2 7 2 6-2v15l-6 2-7-2-6 2z"/>', '#BFE6FF', '#8FD8FF', [2.5, 3.5, 19, 17], [5.5, 7.5, 1.6, 1.1]) +
    `<path d="M8.5 3.5v15M15.5 5.5v15" stroke="${NAVY}" stroke-width="2" stroke-linecap="round"/>`),
  icon('plane', '0 0 24 24',
    '<path d="M2.5 13.5l3-1 3 2 4-1.5-5-6 2.5-.8 7 5 4-1.4c1.2-.4 2.3.6 1.9 1.7-.2.5-.6.9-1.1 1.1L5.5 18z" fill="#FFFFFF"/>'),
  icon('lock', '0 0 24 24',
    '<rect x="5" y="11" width="14" height="10" rx="2.5" fill="#FFFFFF"/>' +
    '<path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="#FFFFFF" stroke-width="2.8"/>'),
  icon('lock_outline', '0 0 24 24',
    '<rect x="5" y="11" width="14" height="10" rx="2.5" fill="none" stroke="#FFFFFF" stroke-width="2.2"/>' +
    '<path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="#FFFFFF" stroke-width="2.2"/>'),
  icon('eye', '0 0 24 24',
    shaded('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/>', '#FFFFFF', '#DCE4EE', [2, 5, 20, 14], null) +
    `<circle cx="12" cy="12" r="3.6" fill="${NAVY}"/><circle cx="13.2" cy="10.8" r="1.1" fill="#FFFFFF"/>`),
  icon('free_move', '0 0 24 24',
    `<g fill="none" stroke="${NAVY}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">` +
    '<path d="M12 3v18M3 12h18"/><path d="M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3"/>' +
    '</g>' + shaded('<rect x="9" y="9" width="6" height="6" rx="1"/>', '#FF6F6F', '#E9505E', [9, 9, 6, 6], [10.7, 10.6, 1, 0.7], 2.2)),
  icon('flame', '0 0 24 24',
    shaded('<path d="M12 2c1 4 5 5.5 5 11a5 5 0 0 1-10 0c0-2.5 1.2-4 2.5-5 .2 1.6.9 2.6 2 3 .3-3.4-.7-6.2.5-9z"/>', '#FFC83D', '#F2A500', [7, 2, 10, 16], [9.6, 11, 1.1, 1.6]) +
    '<path d="M12 13c.8 1.5 2.5 2 2.5 4a2.5 2.5 0 0 1-5 0c0-1.2.8-2 1.5-2.5 0 .8.4 1.3 1 1.5 0-1.2-.3-2 0-3z" fill="#FF6F6F"/>' +
    '<path d="M9.6 17.8a2.5 2.5 0 0 0 4.8 0z" fill="#E9505E"/>'),
  icon('check', '0 0 24 24',
    '<path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
  icon('chevron_left', '0 0 24 24',
    '<path d="M15 5l-7 7 7 7" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
  icon('plane_red', '0 0 24 24',
    shaded('<path d="M2.5 13.5l3-1 3 2 4-1.5-5-6 2.5-.8 7 5 4-1.4c1.2-.4 2.3.6 1.9 1.7-.2.5-.6.9-1.1 1.1L5.5 18z"/>', '#FF6F6F', '#E9505E', [2.5, 6.2, 19, 11.8], [10.2, 8.6, 1.3, 0.8])),
  icon('mountain', '0 0 30 26',
    shaded('<circle cx="22" cy="6" r="3.5"/>', '#FFC83D', '#F2A500', [18.5, 2.5, 7, 7], [20.9, 4.9, 1, 0.8]) +
    shaded('<path d="M2 24 L10 8 L15 15 L19 10 L28 24 Z"/>', '#3DDC6A', '#2BBF55', [2, 8, 26, 16], [9.4, 12.6, 1.1, 1.7])),
  icon('postcards', '0 0 26 24',
    shaded('<rect x="2" y="7" width="19" height="13.5" rx="1.5"/>', '#FF6F6F', '#E9505E', [2, 7, 19, 13.5], null, 2, 'rotate(-8 12 13)') +
    shaded('<rect x="5" y="4" width="19" height="13.5" rx="1.5"/>', '#FFFFFF', '#DCE4EE', [5, 4, 19, 13.5], null) +
    `<rect x="17.3" y="6.6" width="4.2" height="4.8" rx=".6" fill="#FF6F6F" stroke="${NAVY}" stroke-width="1.3"/>` +
    '<path d="M14.6 6.8v8.2M7.8 9h4.4M7.8 11.8h4.4M7.8 14.6h3.2" stroke="#2FA4E7" stroke-width="1.4" stroke-linecap="round"/>'),
];
