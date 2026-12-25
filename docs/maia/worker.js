// Runs Maia-3 (CSSLab, University of Toronto), a network that predicts which move a player of a given rating would choose.
// In: {id, fens, moves, elo}: up to eight positions of the game, oldest first and the current one last, and its legal moves. Out: {id, p}: how likely each move is.
import * as ort from './ort.mjs';
const NAME = 'maia-fff793d46ed2', FILES = 'abcdefgh', PIECES = 'PNBRQKpnbrqk';
// The two large files are kept on the device, apart from the app itself, so an update of Postmortem doesn't download them again.
async function file(name) {
  const c = await caches.open(NAME).catch(() => null);
  let r = await c?.match(name).catch(() => null);
  if (!r) {
    r = await fetch(name);
    if (!r.ok) throw Error(name + ' ' + r.status);
    if (c) { const b = await r.blob(); await c.put(name, new Response(b)).catch(() => {}); r = new Response(b); }
  }
  return new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
// Every board is seen from the side to move: with Black to move, it is turned upside down and the colors swap.
function put(out, slot, fen) {
  const [rows, turn] = fen.split(' '), black = turn === 'b';
  rows.split('/').forEach((row, r) => {
    let f = 0;
    for (const ch of row) {
      if (ch >= '1' && ch <= '8') { f += +ch; continue; }
      const p = PIECES.indexOf(ch), rank = black ? r : 7 - r;
      out[(rank * 8 + f) * 96 + slot * 12 + (black ? (p + 6) % 12 : p)] = 1;
      f++;
    }
  });
}
function spot(u, black) {
  const q = i => { const r = +u[i + 1] - 1; return [FILES.indexOf(u[i]), black ? 7 - r : r]; }, [a, b] = q(0), [c, d] = q(2);
  return u[4] ? 4096 + a * 32 + c * 4 + 'qrbn'.indexOf(u[4]) : (b * 8 + a) * 64 + d * 8 + c;
}
const ready = (async () => {
  const [wasm, model] = await Promise.all([file('runtime.gz'), file('model.gz')]);
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmBinary = wasm;
  const s = await ort.InferenceSession.create(model, {executionProviders: ['wasm'], graphOptimizationLevel: 'all'});
  for (const k of await caches.keys().catch(() => [])) if (k.startsWith('maia-') && k !== NAME) await caches.delete(k);
  return s;
})();
ready.then(() => postMessage({ready: true}), e => postMessage({failed: String(e?.message || e)}));
let last = Promise.resolve();
onmessage = ({data: {id, fens, moves, elo}}) => last = last.then(async () => {
  try {
    const s = await ready, t = new Float32Array(64 * 96), H = fens.slice(-8), black = H[H.length - 1].split(' ')[1] === 'b';
    for (let i = 0; i < 8; i++) put(t, i, H[Math.max(0, i - 8 + H.length)]);
    const e = () => new ort.Tensor('int64', BigInt64Array.of(BigInt(Math.round(elo))), [1]);
    const r = await s.run({tokens: new ort.Tensor('float32', t, [1, 64, 96]), self_elo: e(), oppo_elo: e()});
    const L = r.logits_move.data, x = moves.map(u => L[spot(u, black)]), top = Math.max(...x), p = x.map(v => Math.exp(v - top)), sum = p.reduce((a, b) => a + b, 0);
    for (const k in r) r[k].dispose?.();
    postMessage({id, p: p.map(v => v / sum)});
  } catch (e) { postMessage({id, p: null}); }
});
