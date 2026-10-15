"""Extract the reusable paper cut-out engine from reels/fde-paper/scenes.js into paper_base.js.

Each paper reel then has: paper_base.js (shared) + story.js (init + SCENE for that story).
python make_kit.py
"""
import pathlib

HERE = pathlib.Path(__file__).parent
src = (HERE.parent / "fde-paper" / "scenes.js").read_text(encoding="utf-8").replace("\r\n", "\n")
helpers = src[:src.index("// ---------- timeline from the voice")]
i = src.index("function sheet(col, seed)"); j = src.index("const SCENE = {")
sheets = src[i:j]
caps = src[src.index("// ---------- captions on a torn paper strip"):]
glue = r"""
// ---------- timeline helpers shared by every paper reel ----------
let WORDS = [], LINES = [], T = {}, END = 45, SCN = [], SFX = [];
const A = {};
function wordAt(l, w, nth = 0) { const xs = LINES[l].words.filter(q => norm(q.w) === w); const x = xs[nth] || xs[0]; return x ? x.s : LINES[l].s; }
function cue(k, t, g = 1) { SFX.push({ k, t: +t.toFixed(3), g }); }
// one scene per scene label (first line with that label starts it); returns label -> [first line, last line]
function scenesFromLabels(ids, endPad = 2.4) {
  const first = {}, last = {};
  LINES.forEach((L, i) => { if (first[L.sc] === undefined) first[L.sc] = i; last[L.sc] = i; });
  SCN = ids.map((id, k) => ({ id, t0: k ? LINES[first[id]].s - 0.25 : 0, t1: k < ids.length - 1 ? LINES[first[ids[k + 1]]].s - 0.25 : 0 }));
  END = LINES[LINES.length - 1].e + endPad; SCN[SCN.length - 1].t1 = END;
  T.q = END + 10;
  SCN.slice(1).forEach(s => cue('paper', s.t0, 0.9)); cue('paper', 0.02, 0.8);
  return { first, last };
}
function loadLines(words) {
  TEXP = ctx.createPattern(TEX, 'repeat');
  WORDS = words; LINES = [];
  words.forEach(w => { if (!LINES[w.l]) LINES[w.l] = { s: w.s, e: w.e, words: [], sc: w.sc }; LINES[w.l].e = w.e; LINES[w.l].words.push(w); });
}
// a tag with the handle, used on every end card
function handle(ts, at) { const p = pop(ts, at, 0.4); if (p > 0) tag('@roheit.ai', CX, 1420, { size: 64, font: BF(800, 64), col: P.yellow, s: clamp(p) }); }
// big paper letters, one tile per character
function tiles(s2, x, y, size, cols, ts, at, gap = 0.08) {
  const ch = s2.split(''), w = size * 0.78, tot = ch.length * w; let n = 0;
  ch.forEach((c, i) => { if (c === ' ') return; const p = pop(ts, at + (n++) * gap, 0.3); if (p <= 0) return; const cx = x - tot / 2 + w * (i + 0.5);
    ctx.save(); ctx.translate(cx, y); ctx.rotate(((i * 37) % 7 - 3) * 0.02); ctx.scale(clamp(p), clamp(p));
    paper(jagRect(-w * 0.46, -size * 0.55, w * 0.92, size * 1.1, 900 + i + size), cols[i % cols.length], { sy: 10 }); ink(c, 0, size * 0.06, BF(800, size * 0.82), P.white); ctx.restore(); });
}
"""
out = "// ===== paper cut-out engine (from reels/fde-paper), shared by the paper reels =====\n" + helpers + glue + "\n" + sheets + "\n" + caps
(HERE / "paper_base.js").write_text(out, encoding="utf-8")
print("paper_base.js", len(out), "chars")
