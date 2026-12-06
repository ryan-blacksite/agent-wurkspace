// Sums the size of every Git LFS pointer in the current tree. Free LFS = 1 GiB storage + 1 GiB/month bandwidth.
// Warn at 500 MiB, fail at 900 MiB so the team tells Eli before the free tier is exceeded.
// Reads the committed blobs (pointers), so nothing is downloaded.
import { blobText, trackedBlobs } from "./git-blobs.mjs";

const WARN = 500 * 1024 ** 2;
const FAIL = 900 * 1024 ** 2;
let total = 0;
let count = 0;
for (const b of trackedBlobs()) {
  if (b.size > 1024) continue; // pointers are ~130 bytes
  const m = /^version https:\/\/git-lfs\.github\.com\/spec\/v1\noid sha256:[0-9a-f]{64}\nsize (\d+)\n?$/.exec(blobText(b.oid));
  if (m) {
    total += Number(m[1]);
    count++;
  }
}
const mib = (total / 1024 ** 2).toFixed(1);
console.log(`LFS: ${count} files, ${mib} MiB tracked in the current tree (free limit 1024 MiB).`);
if (total >= FAIL) {
  console.error(`::error::LFS content is ${mib} MiB, over the 900 MiB stop line. Tell Eli before adding more.`);
  process.exit(1);
}
if (total >= WARN) console.log(`::warning::LFS content is ${mib} MiB, over 500 MiB. Tell Eli the project is nearing the free limit.`);
