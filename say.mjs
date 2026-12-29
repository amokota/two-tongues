// node say.mjs "Yarın meeting var"   or   node say.mjs < text.txt
import { readFileSync } from "node:fs"; import { load, prepare } from "./site/core.js";
const D = load(JSON.parse(readFileSync(new URL("./site/words.json", import.meta.url), "utf8")));
const lines = process.argv.length > 2 && process.argv[2] !== "--json" ? process.argv.slice(2) : null;
if (process.argv[2] === "--json") console.log(JSON.stringify(JSON.parse(readFileSync(0, "utf8")).map(t => prepare(t, D))));
else console.log((lines ?? [readFileSync(0, "utf8").trimEnd()]).map(t => prepare(t, D).text).join("\n"));
