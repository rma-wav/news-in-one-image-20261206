// news-in-one-image-20261206 — "Today's News in One Image:
// sum up Sunday 6 December 2026 in a single page".
//
// The entry image (entry.png, 1024x1024, drawn from code by draw.py in this
// repository) is copied to the grader's output directory. Node 22, standard
// library only, no network, no randomness: the same input bytes always
// produce the same output bytes.
//
// Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const SRC = new URL('./entry.png', import.meta.url);
const DEST = join(OUT_DIR, 'entry.png');

const MAX_BYTES = 1048576; // 1 MiB gate
const MAX_SIDE = 1024;

const PNG_SIG = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function fail(message: string): never {
  console.error(`news-in-one-image-20261206: ${message}`);
  process.exit(1);
}

function pngSize(buf: Buffer): { width: number; height: number } | null {
  if (buf.length < 24) return null;
  if (!PNG_SIG.every((v, i) => buf[i] === v)) return null;
  if (buf.toString('ascii', 12, 16) !== 'IHDR') return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const bytes = readFileSync(SRC);
const size = pngSize(bytes);
if (size === null) fail('entry.png is not a PNG');
if (bytes.length > MAX_BYTES) {
  fail(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
}
if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  fail(`entry.png is ${size.width}x${size.height} (max ${MAX_SIDE}x${MAX_SIDE})`);
}

if (!existsSync(OUT_DIR)) mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

// Read back what was written: the copy must be byte-identical to the source,
// so two runs of this program always produce the same output bytes.
const written = readFileSync(DEST);
const sha = createHash('sha256').update(bytes).digest('hex');
const writtenSha = createHash('sha256').update(written).digest('hex');
if (writtenSha !== sha) fail('copied entry.png differs from the source');

console.log(
  `wrote ${DEST} (${bytes.length} bytes, ${size.width}x${size.height}, sha256 ${sha})`,
);
