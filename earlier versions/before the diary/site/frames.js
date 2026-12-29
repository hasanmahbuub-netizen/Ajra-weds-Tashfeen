// Runs beside the page: fetches one picture of a camera move and unpacks it, so scrolling never waits for it.
onmessage = async ({ data: { id, url } }) => { try { const im = await createImageBitmap(await (await fetch(url)).blob()); postMessage({ id, im }, [im]); } catch { postMessage({ id }); } };
