#!/usr/bin/env node
/**
 * Once Human — Portable Offline Targeted NPK Extractor (npk_extract.js)
 * =====================================================================
 * Reads local Steam installation files (ONCE_HUMAN.exe, script.npk, and
 * Documents/script.npk) in read-only mode, locates the embedded 256 KiB ZSTD
 * dictionary inside ONCE_HUMAN.exe, and extracts ONLY the requested target
 * .pyc paths into <outDir>/base/ and <outDir>/patch/.
 *
 * 100% OFFLINE / STATIC — does not modify game files or attach to any process.
 * Requires Node.js v22.15+ / v24+ / v26+ (built-in zlib.zstdDecompressSync).
 *
 * Usage:
 *   node npk_extract.js "<GAME_DIR>" "<OUT_DIR>" '["game_common/data/store_data.pyc", ...]'
 */
'use strict';

const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

if (typeof zlib.zstdDecompressSync !== 'function') {
  console.error('[ERROR] This script requires Node.js with built-in zlib.zstdDecompressSync (Node v22.15+ / v24+ / v26+).');
  process.exit(2);
}

const gameDir = process.argv[2];
const outDir = process.argv[3];
const targetsArg = process.argv[4];

if (!gameDir || !outDir || !targetsArg) {
  console.error('Usage: node npk_extract.js <gameDir> <outDir> <jsonTargetArray>');
  process.exit(2);
}

const targets = new Set(JSON.parse(targetsArg).map(s => s.replace(/\\/g, '/').toLowerCase()));

function findZstdDict(exePath) {
  const needle = Buffer.from('37a430ec6bc74a6a', 'hex');
  const fd = fs.openSync(exePath, 'r');
  const st = fs.fstatSync(fd);
  const chunk = 16 * 1024 * 1024;
  const buf = Buffer.alloc(chunk + 16);
  let pos = 0;
  let found = -1;
  while (pos < st.size) {
    const rd = fs.readSync(fd, buf, 0, Math.min(chunk + 16, st.size - pos), pos);
    const idx = buf.subarray(0, rd).indexOf(needle);
    if (idx !== -1) {
      found = pos + idx;
      break;
    }
    pos += chunk;
  }
  if (found < 0) {
    fs.closeSync(fd);
    throw new Error('Embedded ZSTD dictionary magic (37a430ec6bc74a6a) not found in ONCE_HUMAN.exe');
  }
  const dict = Buffer.alloc(262144);
  fs.readSync(fd, dict, 0, 262144, found);
  fs.closeSync(fd);
  return dict;
}

function parseNpk(npkPath) {
  const fd = fs.openSync(npkPath, 'r');
  const hdr = Buffer.alloc(24);
  fs.readSync(fd, hdr, 0, 24, 0);
  const cnt = hdr.readUInt32LE(4);
  const idxOff = hdr.readUInt32LE(20);
  const idxBuf = Buffer.alloc(cnt * 28);
  fs.readSync(fd, idxBuf, 0, cnt * 28, idxOff);

  const nxfnOff = idxOff + cnt * 28;
  const nxfnHdr = Buffer.alloc(16);
  fs.readSync(fd, nxfnHdr, 0, 16, nxfnOff);
  if (nxfnHdr.subarray(0, 4).toString('ascii') !== 'NXFN') {
    fs.closeSync(fd);
    throw new Error(`Missing NXFN filename table in ${npkPath}`);
  }
  const fnSize = nxfnHdr.readUInt32LE(8);
  const fnBuf = Buffer.alloc(fnSize);
  fs.readSync(fd, fnBuf, 0, fnSize, nxfnOff + 16);
  const rawNames = fnBuf.toString('utf8').split('\0');

  const entries = [];
  let pycCnt = 0;
  for (let i = 0; i < cnt; i++) {
    const o = i * 28;
    const foff = idxBuf.readUInt32LE(o + 4);
    const zsz = idxBuf.readUInt32LE(o + 8);
    const usz = idxBuf.readUInt32LE(o + 12);
    const flags = idxBuf.readUInt32LE(o + 24);
    const name = (rawNames[i] || '').replace(/\\/g, '/');
    if (name.toLowerCase().endsWith('.pyc')) pycCnt++;
    entries.push({ name, foff, zsz, usz, flags });
  }
  return { fd, cnt, pycCnt, entries };
}

function extractTargets(npk, dict, destDir) {
  let ok = 0;
  for (const e of npk.entries) {
    if (!targets.has(e.name.toLowerCase())) continue;
    const raw = Buffer.alloc(e.zsz);
    fs.readSync(npk.fd, raw, 0, e.zsz, e.foff);
    let data = raw;
    if (e.flags === 0) {
      data = raw;
    } else if (e.flags === 5) {
      data = zlib.zstdDecompressSync(raw, dict ? { dictionary: dict } : undefined);
    } else if (e.flags === 4) {
      data = zlib.zstdDecompressSync(raw);
    } else if (e.flags === 1 || e.flags === 2) {
      data = zlib.inflateSync(raw);
    } else {
      try { data = zlib.zstdDecompressSync(raw, dict ? { dictionary: dict } : undefined); }
      catch { try { data = zlib.zstdDecompressSync(raw); } catch { data = raw; } }
    }
    const outPath = path.join(destDir, ...e.name.split('/'));
    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    fs.writeFileSync(outPath, data);
    ok++;
  }
  return ok;
}

const exePath = path.join(gameDir, 'ONCE_HUMAN.exe');
const baseNpkPath = path.join(gameDir, 'script.npk');
const patchNpkPath = path.join(gameDir, 'Documents', 'script.npk');

const dict = findZstdDict(exePath);
const baseNpk = parseNpk(baseNpkPath);
const baseOk = extractTargets(baseNpk, dict, path.join(outDir, 'base'));
fs.closeSync(baseNpk.fd);

let patchEntries = 0;
let patchPyc = 0;
let patchOk = 0;
if (fs.existsSync(patchNpkPath)) {
  const patchNpk = parseNpk(patchNpkPath);
  patchEntries = patchNpk.cnt;
  patchPyc = patchNpk.pycCnt;
  patchOk = extractTargets(patchNpk, null, path.join(outDir, 'patch'));
  fs.closeSync(patchNpk.fd);
}

console.log(JSON.stringify({
  base_entries: baseNpk.cnt,
  base_pyc: baseNpk.pycCnt,
  base_extracted: baseOk,
  patch_entries: patchEntries,
  patch_pyc: patchPyc,
  patch_extracted: patchOk
}));
