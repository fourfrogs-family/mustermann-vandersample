/* Newspapers transcripts and name boxes (Finds > Newspapers), from tools/papers_text.json by tools/papers_daily_15dec.py.
   Do not edit by hand. A clipping from 1964 on, or listed in "held", is never shown as a scan or transcribed (copyright). */
window.FF_PAPER_TEXT = {"texts":{},"boxes":{"img-umjcci9gd5.jpg":[[0.143,0.4619,0.0753,0.0375],[0.229,0.4602,0.0818,0.0381]],"img-yffqpmsb88.jpg":[[0.2585,0.0967,0.1278,0.0659]],"img-zk7kd654p6.jpg":[[0.6772,0.3739,0.1263,0.0523]],"img-7spewaijxg.jpg":[[0.3352,0.3151,0.1085,0.0154],[0.4653,0.3155,0.1852,0.015]],"img-tmzkbrs4p3.jpg":[[0.3125,0.5655,0.2142,0.0312],[0.5631,0.5659,0.1869,0.036]]},"held":[],"ctx":{},"nation":"","heads":{},"secs":{"head:M. Lefaux":"obit"}};
/* Halley 15 Dec 2026: headlines read like a paper's. No "Newspaper item:" or "Obituary of", no year the dateline already
   gives; a written headline from "heads" where there is one. head0 keeps the clipping's own words (sections, keys). */
(function () {
  var H = window.FF_PAPER_TEXT.heads || {}, MON = '(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\\.?';
  function tidy(h) {
    h = String(h || '').replace(/^(?:newspaper item|obituary|death notice|funeral notice)(?:\s+(?:of|for))?\s*[:,]?\s*/i, '')
      .replace(new RegExp('^(?:' + MON + '\\s+)?\\d{4}:\\s*', 'i'), '').replace(new RegExp(',\\s*(?:' + MON + '\\s+)?\\d{4}$', 'i'), '')
      .replace(/([A-Za-z])'([a-z])/g, '$1’$2').trim();
    return h ? h.charAt(0).toUpperCase() + h.slice(1) : h;
  }
  (window.DISCOVERY_PAPERS || []).forEach(function (x) {
    if (x.head0 !== undefined) return;
    var f = x.img ? String(x.img).slice(String(x.img).lastIndexOf('/') + 1) : '';
    x.head0 = x.head; x.head = (f && H[f]) || H['head:' + x.head] || tidy(x.head) || x.head;
  });
})();
