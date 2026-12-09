/**
 * Дууны [start, start + seconds] хэсгийг таслан авч эффект хийгээд WAV blob болгож буцаана.
 * Ингэснээр үр дүнг энгийн <audio> элементээр 0 секундээс тоглуулж болно.
 *
 * effect:
 *   reverse — урвуулж, араас нь тоглуулна
 *   slow    — удаашруулах хурд (0.8 = 80%). Өнгө (pitch) нь бас бууна ("slowed" эффект)
 *   bassDb  — намуухан давтамжийг хэдэн dB-ээр өсгөх (bass boost)
 *   middle  — start-ыг үл тоож дууны яг дунд хэсгээс эхлүүлнэ
 */
export async function processClip(blob, start, seconds, effect = {}) {
  const Ctx = window.AudioContext || window.webkitAudioContext;
  const ctx = new Ctx();
  let buffer;
  try {
    buffer = await ctx.decodeAudioData(await blob.arrayBuffer());
  } finally {
    ctx.close?.();
  }

  if (effect.middle) {
    // Дууны дундаас эхэлнэ (хэсэг нь дууны төгсгөлөөс хэтрэхгүй байхаар)
    start = Math.max(0, Math.min(buffer.duration / 2, buffer.duration - seconds));
  }

  const sr = buffer.sampleRate;
  const numCh = buffer.numberOfChannels;
  const from = Math.min(Math.floor(start * sr), Math.max(0, buffer.length - 1));
  const to = Math.min(buffer.length, from + Math.ceil(seconds * sr));
  const length = to - from;

  const clip = new AudioBuffer({ numberOfChannels: numCh, length, sampleRate: sr });
  for (let c = 0; c < numCh; c++) {
    const data = buffer.getChannelData(c).slice(from, to);
    if (effect.reverse) data.reverse();
    clip.copyToChannel(data, c);
  }

  const speed = effect.slow ?? 1;
  const outLength = Math.ceil(length / speed);
  const offline = new OfflineAudioContext(numCh, outLength, sr);
  const source = offline.createBufferSource();
  source.buffer = clip;
  source.playbackRate.value = speed; // AudioBufferSourceNode хурдаа өөрчлөхөд өнгө нь хамт өөрчлөгдөнө

  let node = source;
  if (effect.bassDb) {
    const bass = offline.createBiquadFilter();
    bass.type = "lowshelf";
    bass.frequency.value = 150;
    bass.gain.value = effect.bassDb;
    // Bass нэмэхэд дуу хэт чангарч хагарахаас сэргийлнэ
    const comp = offline.createDynamicsCompressor();
    comp.threshold.value = -12;
    comp.ratio.value = 6;
    node.connect(bass);
    bass.connect(comp);
    node = comp;
  }
  node.connect(offline.destination);
  source.start();

  const rendered = await offline.startRendering();
  const channels = [];
  for (let c = 0; c < numCh; c++) channels.push(rendered.getChannelData(c));
  return encodeWav(channels, sr, rendered.length);
}

function encodeWav(channels, sampleRate, length) {
  const numCh = channels.length;
  const dataSize = length * numCh * 2;
  const view = new DataView(new ArrayBuffer(44 + dataSize));
  const str = (o, t) => [...t].forEach((ch, i) => view.setUint8(o + i, ch.charCodeAt(0)));

  str(0, "RIFF");
  view.setUint32(4, 36 + dataSize, true);
  str(8, "WAVE");
  str(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, numCh, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * numCh * 2, true);
  view.setUint16(32, numCh * 2, true);
  view.setUint16(34, 16, true);
  str(36, "data");
  view.setUint32(40, dataSize, true);

  let o = 44;
  for (let i = 0; i < length; i++) {
    for (let c = 0; c < numCh; c++) {
      const v = Math.max(-1, Math.min(1, channels[c][i]));
      view.setInt16(o, v < 0 ? v * 0x8000 : v * 0x7fff, true);
      o += 2;
    }
  }
  return new Blob([view], { type: "audio/wav" });
}
