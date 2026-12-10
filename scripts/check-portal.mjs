#!/usr/bin/env node
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { CHANNELS, LANGUAGES, PAGES, pagePath } from "./channels.mjs";
import { FINGERPRINT_GROUPED as FP, fingerprintErrors } from "./signing-key.mjs";

const root = join(fileURLToPath(new URL(".", import.meta.url)), "..");
const site = join(root, "site");
const errors = [];

const gen = spawnSync(process.execPath, [join(root, "scripts/build-portal.mjs"), "--check"], { encoding: "utf8" });
if (gen.status !== 0) errors.push(`stale pages: ${gen.stderr.trim()}`);

for (const page of PAGES.map(([, , path]) => `${path.slice(1)}index.html`)) {
  const html = readFileSync(join(site, page), "utf8");
  for (const [, attrs] of html.matchAll(/<script\b([^>]*)>/gi)) if (!/^\s*src="\/assets\/[a-z-]+\.js"\s+defer\s*$/.test(attrs)) errors.push(`${page}: script other than those of the portal`);
  if (/<script\b[^>]*>[^<]+<\/script>/i.test(html)) errors.push(`${page}: inline script`);
  if (/<style\b|\sstyle=/i.test(html)) errors.push(`${page}: inline style`);
  if (!html.includes(FP)) errors.push(`${page}: fingerprint missing`);
  for (const [, ref] of html.matchAll(/(?:href|src)="(\/[^"#?]*)"/g)) {
    const target = join(site, ref, ref.endsWith("/") ? "index.html" : "");
    if (!existsSync(target)) errors.push(`${page}: broken local link ${ref}`);
  }
}

for (const file of LANGUAGES.map((lang) => `${pagePath(lang, CHANNELS[0]).slice(1)}llms.txt`)) {
  const text = readFileSync(join(site, file), "utf8");
  for (const [url] of text.matchAll(/https?:\/\/[^\s)`>]*[.,;:](?=\s|$)/g)) errors.push(`${file}: punctuation attached to the link ${url}`);
  for (const [, ref] of text.matchAll(/\]\(https:\/\/packages\.bobine\.fit(\/[^\s)]*)\)/g)) {
    const target = join(site, ref, ref.endsWith("/") ? "index.html" : "");
    if (!existsSync(target)) errors.push(`${file}: broken local link ${ref}`);
  }
}

const KEY_COPIES = [
  ["README.md", true],
  ["docs/fr/README.md", true],
  [".github/workflows/verify-repo.yml", true],
  ["docs/SECURITY.md", false],
];
for (const [file, exclusive] of KEY_COPIES) {
  for (const error of fingerprintErrors(readFileSync(join(root, file), "utf8"), { exclusive })) errors.push(`${file}: ${error}`);
}

if (errors.length) { console.error(errors.map((e) => `::error::${e}`).join("\n")); process.exit(1); }
console.log("check-portal: pages up to date, no inline script or style, valid local links.");
