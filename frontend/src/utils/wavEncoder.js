/**
 * WAV Encoder Utility
 * Converts raw PCM audio data from Web Audio API to WAV format blob.
 */

/**
 * Encode raw audio samples to WAV format.
 * @param {Float32Array} samples - Raw PCM audio samples (-1.0 to 1.0)
 * @param {number} sampleRate - Sample rate in Hz
 * @param {number} numChannels - Number of channels (1 = mono)
 * @returns {Blob} - WAV file as Blob
 */
export function encodeWAV(samples, sampleRate = 16000, numChannels = 1) {
  const bitsPerSample = 16;
  const bytesPerSample = bitsPerSample / 8;
  const blockAlign = numChannels * bytesPerSample;
  const dataSize = samples.length * bytesPerSample;

  // WAV header is 44 bytes
  const buffer = new ArrayBuffer(44 + dataSize);
  const view = new DataView(buffer);

  // RIFF header
  writeString(view, 0, "RIFF");
  view.setUint32(4, 36 + dataSize, true); // File size - 8
  writeString(view, 8, "WAVE");

  // Format chunk
  writeString(view, 12, "fmt ");
  view.setUint32(16, 16, true); // Chunk size
  view.setUint16(20, 1, true); // PCM format
  view.setUint16(22, numChannels, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * blockAlign, true); // Byte rate
  view.setUint16(32, blockAlign, true);
  view.setUint16(34, bitsPerSample, true);

  // Data chunk
  writeString(view, 36, "data");
  view.setUint32(40, dataSize, true);

  // Write PCM samples (convert float32 to int16)
  let offset = 44;
  for (let i = 0; i < samples.length; i++) {
    // Clamp to [-1, 1] and convert to 16-bit integer
    const sample = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, sample * 0x7fff, true);
    offset += 2;
  }

  return new Blob([buffer], { type: "audio/wav" });
}

/**
 * Write a string to a DataView at the given offset.
 */
function writeString(view, offset, string) {
  for (let i = 0; i < string.length; i++) {
    view.setUint8(offset + i, string.charCodeAt(i));
  }
}

/**
 * Downsample audio buffer to target sample rate.
 * @param {Float32Array} buffer - Original audio buffer
 * @param {number} originalRate - Original sample rate
 * @param {number} targetRate - Target sample rate (default 16000)
 * @returns {Float32Array} - Downsampled buffer
 */
export function downsample(buffer, originalRate, targetRate = 16000) {
  if (originalRate === targetRate) return buffer;
  if (targetRate > originalRate) {
    throw new Error("Target rate must be lower than original rate");
  }

  const ratio = originalRate / targetRate;
  const newLength = Math.round(buffer.length / ratio);
  const result = new Float32Array(newLength);

  for (let i = 0; i < newLength; i++) {
    const srcIndex = Math.round(i * ratio);
    result[i] = buffer[Math.min(srcIndex, buffer.length - 1)];
  }

  return result;
}
