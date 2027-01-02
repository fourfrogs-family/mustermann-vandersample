/* What Highlight marks in every picture viewer: the part of the record it is shown for (Halley, 2 Jan 2027), else the
   master sheet's Highlight_Box. Built by tools/highlight_boxes_25dec.py. Do not edit by hand. */
window.FF_HL_BOXES = {"img-2kn7xmef8i.jpg":[0.05,0.24,0.92,0.25],"img-5xzz656epe.jpg":[0.04,0.21,0.94,0.135],"img-6tiinfvk37.jpg":[0.04,0.34,0.94,0.13],"img-6vhzu8nzzv.jpg":[0.15,0.23,0.82,0.42],"img-9pxy4j3ys5.jpg":[0.27,0.71,0.2,0.16],"img-fub5dt7ium.jpg":[0.09,0.28,0.8,0.35],"img-jvfkmwv94u.jpg":[0.04,0.25,0.9,0.055],"img-tasah2dq43.jpg":[0.12,0.415,0.79,0.135],"img-wfwz7fxy98.jpg":[0.12,0.495,0.8,0.1],"img-yeww7n6yy5.jpg":[0.22,0.62,0.44,0.11]};
window.FF_HL_PASS = {"head:A Sneak Thief":{"q":[["The thief took","Tresample"]]},"head:An Early Resident Dies":{"q":[["Odile Schaeffer was","Beyond"]]},"head:Golden Wedding":{"q":[["Fifty years","chair"],["Mrs. Brandt came","proposal"]]},"head:List of Letters":{"q":[["Foreign","two)"]]},"head:M. Lefaux":{"q":[["He served in France","road signs"]]},"head:Moline Woman Dies, Age 91":{"q":[["She came from Belgium","year before"]]},"head:Salem Heights":{"q":[["Otto Mustermann","mules"]]},"head:Story of a Songbird":{"q":[["She came from Camborne","word for word"]]},"img-7spewaijxg.jpg":{"b":[[0.1,0.305,0.8,0.085]]},"img-tmzkbrs4p3.jpg":{"b":[[0.11,0.56,0.85,0.23]]},"img-umjcci9gd5.jpg":{"b":[[0.07,0.37,0.86,0.32]]},"img-yffqpmsb88.jpg":{"b":[[0.6,0.515,0.35,0.048],[0.07,0.563,0.88,0.045],[0.07,0.608,0.63,0.045]]},"img-zk7kd654p6.jpg":{"b":[[0.1,0.55,0.8,0.2]]}};
/* FFPassages: the one place every viewer asks what to highlight.
   passage(src) -> { b, q, who } or null; boxes(src) -> [[x, y, w, h], ...]; quotes(src) -> [[start, end], ...];
   mark(root, quotes) marks those words in typed text, and clears older marks first. */
(function () {
  var P = window.FF_HL_PASS, B = window.FF_HL_BOXES;
  function keys(s) {   // web copies swap .png for .jpg
    s = String(s || ''); if (s.slice(0, 5) === 'head:') return [s];
    s = s.split('?')[0].split('#')[0]; s = s.slice(s.lastIndexOf('/') + 1);
    var stem = s.replace(/\.[a-z0-9]+$/i, '');
    return [s].concat(['.jpg', '.png', '.jpeg', '.webp'].map(function (e) { return stem + e; }));
  }
  function find(M, s) { var k = keys(s); for (var i = 0; i < k.length; i++) if (Object.prototype.hasOwnProperty.call(M, k[i])) return M[k[i]]; return null; }
  function passage(s) { return find(P, s); }
  function boxes(s) { var p = passage(s), b = find(B, s); return p && p.b ? p.b : b ? [b] : []; }
  function quotes(s) { var p = passage(s); return p && p.q || []; }
  function clear(root) { [].slice.call(root.querySelectorAll('mark.ff-pass')).forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize(); }); }
  function mark(root, q) {
    var key = JSON.stringify(q || []), one = root.firstElementChild;
    if (root._ffKey === key && root._ffOne === one) return;   // already marked; a scroll or a resize asks again
    clear(root); root._ffKey = key; root._ffOne = one;
    [].slice.call(root.querySelectorAll('p, dd, li')).forEach(function (el) {
      q.forEach(function (w) {
        var t = el.textContent, a = t.indexOf(w[0]), z = a < 0 ? -1 : t.indexOf(w[1], a); if (z < 0) return;
        z += w[1].length; if (/[.,;:!?)\u201d"]/.test(t.charAt(z))) z++;
        var walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), at = 0, list = [], x;
        while ((x = walk.nextNode())) { var e = at + x.nodeValue.length; if (e > a && at < z) list.push([x, Math.max(0, a - at), Math.min(x.nodeValue.length, z - at)]); at = e; }
        list.forEach(function (c) { var r = document.createRange(), m = document.createElement('mark'); m.className = 'ff-pass'; r.setStart(c[0], c[1]); r.setEnd(c[0], c[2]); r.surroundContents(m); });
      });
    });
  }
  var css = document.createElement('style');
  css.textContent = 'mark.ff-pass{background:#fbe36a;color:inherit;padding:0;border-radius:0;-webkit-box-decoration-break:clone;box-decoration-break:clone}';
  document.head.appendChild(css);
  window.FFPassages = { passage: passage, boxes: boxes, quotes: quotes, mark: mark, clear: clear };
  var T = window.FF_PAPER_TEXT = window.FF_PAPER_TEXT || { texts: {}, boxes: {} }; T.boxes = T.boxes || {};   // the viewers that read FF_PAPER_TEXT.boxes get the same answer
  Object.keys(T.boxes).forEach(function (k) { T.boxes[k] = boxes(k); });
  [P, B].forEach(function (M) { for (var k in M) if (k.slice(0, 5) !== 'head:') keys(k).forEach(function (j) { T.boxes[j] = boxes(k); }); });
})();
