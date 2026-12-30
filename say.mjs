// node say.mjs "Yarın meeting var"   or   node say.mjs < text.txt   Azerbaijani: node say.mjs --az "Sabah meeting var"
import { readFileSync } from "node:fs"; import { load, prepare } from "./site/core.js";
const args = process.argv.slice(2), take = f => { const i = args.indexOf(f); if (i >= 0) args.splice(i, 1); return i >= 0; }, az = take("--az"), json = take("--json");
const D = load(JSON.parse(readFileSync(new URL(az ? "./site/words.az.json" : "./site/words.json", import.meta.url), "utf8")));
const lines = args.length ? args : null;
if (json) console.log(JSON.stringify(JSON.parse(readFileSync(0, "utf8")).map(t => prepare(t, D))));
else console.log((lines ?? [readFileSync(0, "utf8").trimEnd()]).map(t => prepare(t, D).text).join("\n"));
