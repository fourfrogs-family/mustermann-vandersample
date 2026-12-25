/* Highlight boxes for every picture viewer (Halley, 25 Dec 2026), from the master sheet's Highlight_Box by
   tools/highlight_boxes_25dec.py. Do not edit by hand. Newspapers name boxes win where a clipping has them. */
window.FF_HL_BOXES = {};
(function () { var B = window.FF_HL_BOXES, T = window.FF_PAPER_TEXT = window.FF_PAPER_TEXT || { texts: {}, boxes: {} }; T.boxes = T.boxes || {};
  for (var k in B) [''].concat(['.jpg', '.png', '.jpeg']).forEach(function (e) { var j = e ? k.replace(/\.[a-z0-9]+$/i, e) : k;   // web copies swap .png for .jpg
    if (!(T.boxes[j] && T.boxes[j].length)) T.boxes[j] = [B[k]]; }); })();
