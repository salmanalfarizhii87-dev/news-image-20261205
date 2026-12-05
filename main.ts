// Entry for make.fun bounty news-image-20261205: writes the day's news poster to
// /output/entry.png. The poster is the entry.png beside this file; this program
// checks that it is a picture the gate will take, then writes it out unchanged.
//
// Outside the grader's container MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const source = new URL('./entry.png', import.meta.url);
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const outputFile = join(outputDir, 'entry.png');

/** Width and height from a PNG IHDR or a JPEG SOF header, or null when neither. */
function pictureSize(bytes: Buffer): { width: number; height: number } | null {
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = bytes.length >= 24 && pngMagic.every((v, i) => bytes[i] === v);
  if (isPng && bytes.toString('latin1', 12, 16) === 'IHDR') {
    return { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) };
  }
  if (bytes.length < 4 || bytes[0] !== 0xff || bytes[1] !== 0xd8) return null;
  let at = 2;
  while (at + 9 <= bytes.length && bytes[at] === 0xff) {
    const marker = bytes[at + 1]!;
    if (marker === 0xff) {
      at += 1;
      continue;
    }
    const standalone = marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8);
    if (standalone) {
      at += 2;
      continue;
    }
    const isFrame = marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isFrame) {
      return { width: bytes.readUInt16BE(at + 7), height: bytes.readUInt16BE(at + 5) };
    }
    if (marker === 0xd9 || marker === 0xda) return null;
    at += 2 + bytes.readUInt16BE(at + 2);
  }
  return null;
}

const bytes = readFileSync(source);
const size = pictureSize(bytes);
if (size === null) {
  console.error('entry.png is neither a PNG nor a JPEG');
  process.exitCode = 1;
} else if (bytes.length > MAX_BYTES || size.width > MAX_SIDE || size.height > MAX_SIDE) {
  console.error(`entry.png is ${bytes.length} bytes at ${size.width}x${size.height}`);
  process.exitCode = 1;
} else {
  mkdirSync(outputDir, { recursive: true });
  copyFileSync(source, outputFile);
  console.log(`wrote ${outputFile}: ${size.width}x${size.height}, ${statSync(outputFile).size} bytes`);
}
