(async () => {
  const { distortion } = await import('/brand/distortion.js');
  const image = document.querySelector('.scene picture img');
  const canvas = document.querySelector('.scene canvas');
  const alignY = parseFloat(getComputedStyle(image).objectPosition.split(' ')[1]) / 100;
  const intensity = Number(canvas.dataset.intensity);
  const effect = distortion(canvas, image, {
    mode: 'mix', intensity, pointerIntensity: intensity, seed: 872143, alignY, motion: false,
  });
  effect.update({});

  const layer = canvas.previousElementSibling;
  const art = image.getBoundingClientRect();
  const box = layer.getBoundingClientRect();
  if (['x','y','width','height'].some(key => Math.abs(art[key] - box[key]) > 1)) {
    throw new Error('The effect must stay inside the painting.');
  }
  const pixels = layer.getContext('2d').getImageData(0, 0, layer.width, layer.height).data;
  if (!pixels.some((value, i) => i % 4 === 3 && value > 0)) {
    throw new Error('Missing engraving effect.');
  }
})()
