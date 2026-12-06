// Calls the Python fixer through Flutter. Android only (Windows uses a different host).
// cutoutBlob: the cutout PNG with the blue stage-1 circles drawn on it (exactly what fix_cutout.py --cutout expects)
// maskBlob (optional): white-on-black PNG, photo-sized, with the stage-2 circles
// Returns a PNG Blob. Throws Error(message) on failure.
(function () {
  function toB64(blob) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(String(r.result).split(',')[1]); };
      r.onerror = function () { rej(new Error('could not read image')); };
      r.readAsDataURL(blob);
    });
  }
  function fromB64(b64) {
    var bin = atob(b64), n = bin.length, u = new Uint8Array(n);
    for (var i = 0; i < n; i++) u[i] = bin.charCodeAt(i);
    return new Blob([u], { type: 'image/png' });
  }
  window.fixCutoutWithPython = async function (cutoutBlob, originalBlob, maskBlob) {
    var h = window.flutter_inappwebview;
    if (!h || !h.callHandler) throw new Error('Python fixer is only available in the Android app');
    var res = await h.callHandler('fixCutout', await toB64(cutoutBlob), await toB64(originalBlob), maskBlob ? await toB64(maskBlob) : '');
    if (!res || !res.ok) throw new Error((res && res.error) || 'fix failed');
    return fromB64(res.png);
  };
})();
