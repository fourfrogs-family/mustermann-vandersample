/* Highlight boxes for every picture viewer (Halley, 25 Dec 2026), from the master sheet's Highlight_Box by
   tools/highlight_boxes_25dec.py. Do not edit by hand. Newspapers name boxes win where a clipping has them. */
window.FF_HL_BOXES = {"img-2kn7xmef8i.jpg":[0.05,0.24,0.92,0.25],"img-5xzz656epe.jpg":[0.04,0.21,0.94,0.135],"img-6tiinfvk37.jpg":[0.04,0.34,0.94,0.13],"img-6vhzu8nzzv.jpg":[0.15,0.23,0.82,0.42],"img-9pxy4j3ys5.jpg":[0.27,0.71,0.2,0.16],"img-fub5dt7ium.jpg":[0.09,0.28,0.8,0.35],"img-jvfkmwv94u.jpg":[0.04,0.25,0.9,0.055],"img-tasah2dq43.jpg":[0.12,0.415,0.79,0.135],"img-wfwz7fxy98.jpg":[0.12,0.495,0.8,0.1],"img-yeww7n6yy5.jpg":[0.22,0.62,0.44,0.11]};
(function () { var B = window.FF_HL_BOXES, T = window.FF_PAPER_TEXT = window.FF_PAPER_TEXT || { texts: {}, boxes: {} }; T.boxes = T.boxes || {};
  for (var k in B) [''].concat(['.jpg', '.png', '.jpeg']).forEach(function (e) { var j = e ? k.replace(/\.[a-z0-9]+$/i, e) : k;   // web copies swap .png for .jpg
    if (!(T.boxes[j] && T.boxes[j].length)) T.boxes[j] = [B[k]]; }); })();
