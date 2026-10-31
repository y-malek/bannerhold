#!/usr/bin/env node
// Render pixelfx effects (https://github.com/patch-gg/pixelfx, MIT) with candidate palette ramps and measure how
// well each buffer keeps to the palette (ART_BIBLE.md Appendix B #18). Writes, per effect, a strip of every
// second frame (row 1 the colour buffer, row 2 the additive light buffer, row 3 both, as the library's sheets
// bake them) on the lane path colour, and report.json with the counts.
//
// Needs Node 18+ and a pixelfx checkout; it imports the library's own tools, nothing is installed.
//
//   node tools/art/probe_pixelfx.mjs <pixelfx checkout> docs/art/proposals/guildhall-256/guildhall-256.hex docs/art/proposals/pixelfx

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const [root, hexFile, out] = process.argv.slice(2);
if (!out) {
  console.error("usage: node tools/art/probe_pixelfx.mjs <pixelfx checkout> <palette.hex> <out dir>");
  process.exit(1);
}
const lib = await import(pathToFileURL(join(root, "tools/lib/fxlib.mjs")).href);
const { encodePNG } = await import(pathToFileURL(join(root, "tools/lib/png.mjs")).href);
const pal = new Set(readFileSync(hexFile, "utf8").split(/\s+/).filter(Boolean).map((h) => h.toLowerCase()));

// guildhall-256 ramps, dark to bright
const FIRE = ["#29140f", "#7c1500", "#a73700", "#d15a00", "#fb7f00", "#ff9d4f", "#fac053", "#f6e742", "#fafabb"];
const HOLY = ["#422700", "#75500f", "#a3803d", "#d0b472", "#e7cf90", "#f2f0d6", "#ffffff"];
const TESTS = [["impacts/hit-spark", FIRE], ["fire/torch", FIRE], ["holy/heal", HOLY]];
const PATH = [0x89, 0x56, 0x54];

const hex6 = (c) => [c & 255, (c >>> 8) & 255, (c >>> 16) & 255].map((v) => v.toString(16).padStart(2, "0")).join("");

mkdirSync(out, { recursive: true });
const report = [];
for (const [id, ramp] of TESTS) {
  const fx = await lib.loadEffect(id);
  const r = lib.renderFrames(fx, { options: { palette: ramp }, actor: false, bg: "none" });
  let opaque = 0, translucent = 0, lit = 0;
  const off = new Map();
  for (const f of r.frames) {
    for (let i = 0; i < f.raw.length; i++) {
      const c = f.raw[i], a = c >>> 24;
      if (a === 255) {
        opaque++;
        const h = hex6(c);
        if (!pal.has(h)) off.set(h, (off.get(h) ?? 0) + 1);
      } else if (a > 0) translucent++;
      if (f.light[i] & 0xffffff) lit++;
    }
  }
  const offPx = [...off.values()].reduce((s, v) => s + v, 0);
  report.push({
    id, canvas: fx.meta.size, frames: r.n, fps: r.fps, colour_px_opaque: opaque, colour_px_off_palette: offPx,
    off_palette_colours: off.size, colour_px_translucent: translucent, light_px: lit,
  });

  const pick = r.frames.filter((_, i) => i % 2 === 0), w = r.w, h = r.h, W = w * pick.length, H = h * 3;
  const img = new Uint8ClampedArray(W * H * 4);
  for (let i = 0; i < W * H; i++) img.set([...PATH, 255], i * 4);
  const over = (j, rgb, a) => { for (let o = 0; o < 3; o++) img[j + o] = rgb[o] * a + img[j + o] * (1 - a); };
  pick.forEach((f, k) => {
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = y * w + x, c = f.raw[i], l = f.light[i], at = (row) => ((row * h + y) * W + k * w + x) * 4;
        if (c >>> 24) over(at(0), [c & 255, (c >>> 8) & 255, (c >>> 16) & 255], (c >>> 24) / 255);
        if (l & 0xffffff) {
          const j = at(1);
          for (let o = 0; o < 3; o++) img[j + o] = Math.min(255, img[j + o] + ((l >>> (8 * o)) & 255));
        }
        over(at(2), f.clear.subarray(i * 4, i * 4 + 3), f.clear[i * 4 + 3] / 255);
      }
  });
  writeFileSync(join(out, id.replace("/", "_") + ".png"), encodePNG(W, H, img));
}
writeFileSync(join(out, "report.json"), JSON.stringify(report, null, 1) + "\n");
for (const e of report)
  console.log(`${e.id}  ${e.canvas.join("x")}  ${e.frames} frames  colour ${e.colour_px_opaque} px, ${e.colour_px_off_palette} off the palette` +
    ` (${e.off_palette_colours} colours), ${e.colour_px_translucent} translucent  light ${e.light_px} px`);
