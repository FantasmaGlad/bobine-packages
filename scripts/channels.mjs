export const CHANNELS = ["stable", "beta", "canary"];
export const LANGUAGES = ["en", "fr"];

export function pagePath(lang, channel) {
  return `${lang === "en" ? "/" : `/${lang}/`}${channel === CHANNELS[0] ? "" : `${channel}/`}`;
}

export const PAGES = LANGUAGES.flatMap((lang) => CHANNELS.map((channel) => [lang, channel, pagePath(lang, channel)]));
