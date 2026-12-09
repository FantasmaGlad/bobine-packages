export const FINGERPRINT = "B77D96D72F84F36ACAA3F8729CBF497D829EE15A";
export const FINGERPRINT_GROUPED = FINGERPRINT.match(/.{4}/g).join(" ");

function written(text) {
  return [...text.matchAll(/\b[0-9A-F]{4}(?: {0,2}[0-9A-F]{4}){9}\b/g)].map(([value]) =>
    value.replace(/ /g, ""),
  );
}

export function fingerprintErrors(text, { exclusive = true } = {}) {
  const found = written(text);
  if (!found.includes(FINGERPRINT)) return ["no signing key fingerprint"];
  if (!exclusive) return [];
  return found
    .filter((value) => value !== FINGERPRINT)
    .map((value) => `fingerprint ${value} is not the signing key`);
}
