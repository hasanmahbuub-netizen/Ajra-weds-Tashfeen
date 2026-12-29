// Runs beside the page (three workers): fetches one picture and unpacks it, so the page only has to pass plain numbers on.
onmessage = async ({ data: { id, url, most } }) => {
  try {
    const im = await createImageBitmap(await (await fetch(url)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), n = Math.min(most, im.width);
    const c = new OffscreenCanvas(n, n), g = c.getContext('2d', { willReadFrequently: true, alpha: false }); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, n, n); im.close();
    const d = g.getImageData(0, 0, n, n).data.buffer; postMessage({ id, n, d }, [d]);
  } catch (e) { postMessage({ id, e: String(e) }); }
};
