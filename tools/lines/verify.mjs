// Checks what the crew say (CAST in mods/serenity-agents/lib.js). Run: node tools/lines/verify.mjs
//  - each of the nine has at least FEWEST lines for every status, none said twice;
//  - blocked and done fit one line of COLS (blocked shares the subtitle with the agent's reason,
//    and both show on the toast's single line); working and idle fit two;
//  - a line is picked the same way every time for the same agent and moment, and every line
//    can come up.
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const { JOBS, castLine, castLines, lineSeed, wrapLines } = await import(join(root, "mods", "serenity-agents", "lib.js"));

const COLS = 29;
const ROWS = { working: 2, blocked: 1, done: 1, idle: 2 };
const FEWEST = 5;
const bad = [];
let count = 0;

for (const job of JOBS) {
  const mine = new Set();
  for (const [status, rows] of Object.entries(ROWS)) {
    const lines = castLines(job, status);
    if (lines.length < FEWEST) bad.push(`${job}: ${lines.length} ${status} lines, wants at least ${FEWEST}`);
    for (const line of lines) {
      count += 1;
      if (typeof line !== "string" || line.trim() !== line || line === "") { bad.push(`${job} ${status}: not a clean line: ${JSON.stringify(line)}`); continue; }
      if (mine.has(line)) bad.push(`${job}: says "${line}" twice`);
      mine.add(line);
      const wrapped = wrapLines(line, COLS, rows);
      if (wrapped.join(" ") !== line) bad.push(`${job} ${status}: "${line}" (${line.length}) does not fit ${rows} x ${COLS}`);
    }
    // Picks: steady for one moment, and over many moments every line turns up.
    const seen = new Set();
    for (let i = 0; i < 400; i++) {
      const seed = lineSeed({ address: `local:w${i % 7}:p${i % 3}`, since: 1765000000000 + i * 7919 });
      const pick = castLine(job, status, seed);
      if (pick !== castLine(job, status, seed)) bad.push(`${job} ${status}: the pick changed for one seed`);
      seen.add(pick);
    }
    if (seen.size !== lines.length) bad.push(`${job} ${status}: only ${seen.size} of ${lines.length} lines ever picked`);
    if (lines.length > 0 && castLine(job, status) !== lines[0]) bad.push(`${job} ${status}: no seed should give the first line`);
  }
}
if (castLine(null, "idle", "x") !== "..." || castLine("nobody", "done", "x") !== "It's done.") bad.push("a tab with no character should get the plain line");

if (bad.length > 0) {
  console.error(bad.join("\n"));
  process.exit(1);
}
console.log(`ok: ${count} lines for ${JOBS.length} of the crew`);
