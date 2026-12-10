#!/usr/bin/env node
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { CHANNELS, LANGUAGES, PAGES, pagePath } from "./channels.mjs";
import { FINGERPRINT as FP_RAW, FINGERPRINT_GROUPED as FP } from "./signing-key.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "site");
const SITE = "https://packages.bobine.fit";

const commands = (channel) => ({
  apt: `sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL ${SITE}/bobine.gpg | sudo gpg --dearmor --yes -o /etc/apt/keyrings/bobine.gpg
echo "deb [signed-by=/etc/apt/keyrings/bobine.gpg] ${SITE}/debian ${channel} main" | sudo tee /etc/apt/sources.list.d/bobine.list
sudo apt update && sudo apt install bobine`,
  dnf5: `sudo dnf config-manager addrepo --from-repofile=${SITE}/fedora/bobine-${channel}.repo
sudo dnf install bobine`,
  dnf4: `sudo dnf config-manager --add-repo ${SITE}/fedora/bobine-${channel}.repo
sudo dnf install bobine`,
  pacmanKey: `curl -fsSL ${SITE}/bobine.gpg | sudo pacman-key --add -
sudo pacman-key --lsign-key ${FP_RAW}`,
  pacmanConf: `[bobine]
SigLevel = Required DatabaseOptional
Server = ${SITE}/arch/${channel}/$arch`,
});

const L = {
  en: {
    other: "fr",
    otherLabel: "Français",
    title: "Bobine Linux packages",
    description: "Signed APT, DNF and Pacman repositories for Bobine, on x86_64 and aarch64, with stable, beta and canary channels.",
    channelTitle: (channel) => `${channel} channel`,
    channelText: (channel) => `Commands of this page: ${channel} channel. Architectures: x86_64 and aarch64.`,
    lead: "Signed package repositories for Bobine, free software (AGPL-3.0) for video and audio playout in gyms.",
    key: "Signing key:",
    fingerprint: "Fingerprint:",
    security: "Security",
    apt: "Debian, Ubuntu (APT)",
    dnf: "Fedora, RHEL (DNF)",
    dnf5: "DNF 5 (Fedora 41 and later):",
    dnf4: "DNF 4 (Fedora 39 and 40, RHEL 10):",
    pacman: "Arch Linux (Pacman)",
    pacmanConf: "Add to /etc/pacman.conf, then run sudo pacman -Syu bobine:",
    channels: "Channels",
    indexes: "Repository indexes",
    docs: ["https://bobine.fit/en/commands", "Commands"],
    hosts: "packages.bobine.fit is the only repository host: apt.bobine.fit, rpm.bobine.fit and arch.bobine.fit redirect here.",
    sites: "Related sites",
    colon: ": ",
  },
  fr: {
    other: "en",
    otherLabel: "English",
    title: "Paquets Linux Bobine",
    description: "Dépôts APT, DNF et Pacman signés pour Bobine, en x86_64 et aarch64, avec les canaux stable, beta et canary.",
    channelTitle: (channel) => `canal ${channel}`,
    channelText: (channel) => `Commandes de cette page : canal ${channel}. Architectures : x86_64 et aarch64.`,
    lead: "Dépôts de paquets signés pour Bobine, logiciel libre (AGPL-3.0) de diffusion vidéo et audio pour les salles de sport.",
    key: "Clé de signature :",
    fingerprint: "Empreinte :",
    security: "Sécurité",
    apt: "Debian, Ubuntu (APT)",
    dnf: "Fedora, RHEL (DNF)",
    dnf5: "DNF 5 (Fedora 41 et suivantes) :",
    dnf4: "DNF 4 (Fedora 39 et 40, RHEL 10) :",
    pacman: "Arch Linux (Pacman)",
    pacmanConf: "Ajoutez à /etc/pacman.conf, puis lancez sudo pacman -Syu bobine :",
    channels: "Canaux",
    indexes: "Index des dépôts",
    docs: ["https://bobine.fit/fr/commandes", "Commandes"],
    hosts: "packages.bobine.fit est le seul hôte des dépôts : apt.bobine.fit, rpm.bobine.fit et arch.bobine.fit redirigent ici.",
    sites: "Sites liés",
    colon: " : ",
  },
};

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const pre = (s) => `<pre><code>${esc(s)}</code></pre>`;

function channelLinks(lang, current) {
  return CHANNELS.map((channel) => (channel === current ? channel : `<a href="${pagePath(lang, channel)}">${channel}</a>`)).join(" · ");
}

function page(lang, channel) {
  const t = L[lang];
  const c = commands(channel);
  const title = channel === CHANNELS[0] ? t.title : `${t.title}, ${t.channelTitle(channel)}`;
  return `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(t.description)}">
<link rel="canonical" href="${SITE}${pagePath(lang, channel)}">
${alternates(channel, (code, href) => `<link rel="alternate" hreflang="${code}" href="${SITE}${href}">`).join("\n")}
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/copy.js" defer></script>
</head>
<body>
<main>
<header>
<h1>${esc(title)}</h1>
<p class="lead">${esc(t.lead)}</p>
<p class="key">${esc(t.key)} <a href="/bobine.gpg">bobine.gpg</a> · ${esc(t.fingerprint)} <code>${FP}</code></p>
</header>
<div>
<section>
<h2>${t.apt}</h2>
${pre(c.apt)}
</section>
<section>
<h2>${t.dnf}</h2>
<p>${esc(t.dnf5)}</p>
${pre(c.dnf5)}
<p>${esc(t.dnf4)}</p>
${pre(c.dnf4)}
</section>
<section>
<h2>${t.pacman}</h2>
${pre(c.pacmanKey)}
<p>${esc(t.pacmanConf)}</p>
${pre(c.pacmanConf)}
</section>
</div>
<div>
<section>
<h2>${t.channels}</h2>
<p>${esc(t.channelText(channel))}</p>
<p>${channelLinks(lang, channel)}</p>
</section>
<section>
<h2>${t.indexes}</h2>
<p><a href="/debian/">debian/</a> · <a href="/fedora/">fedora/</a> · <a href="/arch/">arch/</a></p>
</section>
</div>
</main>
<footer>
<p><a href="https://bobine.fit">bobine.fit</a> · <a href="${t.docs[0]}">${t.docs[1]}</a> · <a href="https://security.bobine.fit">${t.security}</a> · <a href="https://github.com/FantasmaGlad/Bobine">GitHub</a> · <a href="${pagePath(t.other, channel)}">${t.otherLabel}</a></p>
</footer>
</body>
</html>
`;
}

function notFound() {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>404 · packages.bobine.fit</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<main>
<h1>404</h1>
<p>Page introuvable. Page not found.</p>
</main>
<footer>
<p><a href="https://bobine.fit">bobine.fit</a> · <a href="https://security.bobine.fit">security</a> · <a href="https://github.com/FantasmaGlad/Bobine">GitHub</a> · <a href="/">packages</a></p>
</footer>
</body>
</html>
`;
}

const FAMILIES = ["debian", "fedora", "arch"];
const SITES = ["https://bobine.fit", "https://docs.bobine.fit", "https://security.bobine.fit"];
const fence = (lang, code) => [`\`\`\`${lang}`, code, "\`\`\`", ""];

function llmsChannel(t, channel) {
  const c = commands(channel);
  return [
    `## ${t.channelTitle(channel)}`, "",
    `### ${t.apt}`, "", ...fence("sh", c.apt),
    `### ${t.dnf}`, "", t.dnf5, "", ...fence("sh", c.dnf5), t.dnf4, "", ...fence("sh", c.dnf4),
    `### ${t.pacman}`, "", ...fence("sh", c.pacmanKey), t.pacmanConf, "", ...fence("ini", c.pacmanConf),
  ];
}

function llms(lang) {
  const t = L[lang];
  return [
    `# ${t.title}`, "", `> ${t.lead}`, "",
    `${t.otherLabel}${t.colon}${SITE}${pagePath(t.other, CHANNELS[0])}llms.txt`, "",
    `- ${t.key} [bobine.gpg](${SITE}/bobine.gpg)`,
    `- ${t.fingerprint} \`${FP}\``,
    `- ${t.hosts}`, "",
    ...CHANNELS.flatMap((channel) => llmsChannel(t, channel)),
    `## ${t.indexes}`, "", ...FAMILIES.map((family) => `- [${family}/](${SITE}/${family}/)`), "",
    `## ${t.sites}`, "",
    ...SITES.map((url) => `- [${url.slice(8)}](${url}), [llms.txt](${url}/llms.txt)`),
    `- [${t.docs[1]}](${t.docs[0]})`,
    "- [GitHub](https://github.com/FantasmaGlad/Bobine)",
  ].join("\n") + "\n";
}

function alternates(channel, format) {
  return [...LANGUAGES, "x-default"].map((lang) => format(lang, pagePath(lang === "x-default" ? LANGUAGES[0] : lang, channel)));
}

function sitemap() {
  const urls = PAGES.map(([, channel, path]) => [
    "  <url>", `    <loc>${SITE}${path}</loc>`,
    ...alternates(channel, (lang, href) => `    <xhtml:link rel="alternate" hreflang="${lang}" href="${SITE}${href}"/>`),
    "  </url>",
  ].join("\n"));
  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
${urls.join("\n")}
</urlset>
`;
}

const outputs = {
  ...Object.fromEntries(PAGES.map(([lang, channel, path]) => [`${path.slice(1)}index.html`, page(lang, channel)])),
  "404.html": notFound(),
  ...Object.fromEntries(LANGUAGES.map((lang) => [`${pagePath(lang, CHANNELS[0]).slice(1)}llms.txt`, llms(lang)])),
  "robots.txt": `User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap.xml\n`,
  "sitemap.xml": sitemap(),
};
const check = process.argv.includes("--check");
let stale = 0;
for (const [file, content] of Object.entries(outputs)) {
  const target = join(root, file);
  if (check) {
    let current = "";
    try { current = readFileSync(target, "utf8"); } catch { }
    if (current !== content) { console.error(`${file} is stale: node scripts/build-portal.mjs`); stale++; }
  } else {
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, content);
  }
}
if (stale) process.exit(1);
console.log(check ? "Portal pages up to date." : "Portal pages generated.");
