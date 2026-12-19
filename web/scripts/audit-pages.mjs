import assert from "node:assert/strict";
import { readdirSync, readFileSync, lstatSync } from "node:fs";
import { pagesBase } from "./pages-base.mjs";
import { verified } from "./project.mjs";

assert.deepEqual(readdirSync("dist").sort(), ["assets", "index.html"]);
assert(lstatSync("dist/assets").isDirectory());
assert(lstatSync("dist/index.html").isFile());
const assets = readdirSync("dist/assets");
for (const [stem, ext] of [
  ["index", "js"],
  ["react", "js"],
  ["charts", "js"],
  ["index", "css"],
  ["inter-latin-wght-normal", "woff2"],
  ["meridian", "png"],
]) {
  assert.equal(
    assets.filter((file) =>
      new RegExp("^" + stem + "-[\\w-]+\\." + ext + "$").test(file),
    ).length,
    1,
  );
}
assert.equal(assets.length, 6);
const html = readFileSync("dist/index.html", "utf8");
const links = [...html.matchAll(/(?:src|href)="([^"]+)"/g)].map(
  (match) => match[1],
);
assert(links.length >= 3);
for (const link of links) {
  assert(link.startsWith(pagesBase + "assets/"));
  assert(assets.includes(link.slice((pagesBase + "assets/").length)));
}
const forbidden =
  /-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|\b(?:gh[pousr]_[\w]{20,}|github_pat_[\w]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[\w-]{35}|sk-[\w-]{20,})\b|employee_id|predicted_themes|comment_text|outputs\/private|sourceMappingURL=/i;
for (const path of [
  "dist/index.html",
  ...assets.map((name) => "dist/assets/" + name),
]) {
  assert(lstatSync(path).isFile(), path);
  const data = readFileSync(path);
  if (/\.(js|css|html)$/.test(path))
    assert(!forbidden.test(data.toString()), path);
  if (path.endsWith(".png"))
    assert.deepEqual(data, verified("meridian_brand_logo.png"));
}
console.log(
  "Approved Pages artifact inventory and repository asset URLs verified.",
);
