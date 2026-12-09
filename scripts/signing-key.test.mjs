import assert from "node:assert/strict";
import test from "node:test";
import { FINGERPRINT, FINGERPRINT_GROUPED, fingerprintErrors } from "./signing-key.mjs";

const OTHER = "0123456789ABCDEF0123456789ABCDEF01234567";

test("the grouped form holds ten groups of four", () => {
  assert.equal(FINGERPRINT_GROUPED.split(" ").length, 10);
  assert.equal(FINGERPRINT_GROUPED.replace(/ /g, ""), FINGERPRINT);
});

test("the compact, grouped and gpg forms are accepted", () => {
  const gpg = `${FINGERPRINT_GROUPED.slice(0, 24)}  ${FINGERPRINT_GROUPED.slice(25)}`;
  for (const form of [FINGERPRINT, FINGERPRINT_GROUPED, gpg]) {
    assert.deepEqual(fingerprintErrors(`key ${form} here`), []);
  }
});

test("a text without fingerprint is refused", () => {
  assert.deepEqual(fingerprintErrors("no key here"), ["no signing key fingerprint"]);
});

test("a text that only holds another fingerprint is refused", () => {
  assert.deepEqual(fingerprintErrors(OTHER), ["no signing key fingerprint"]);
  assert.deepEqual(fingerprintErrors(OTHER, { exclusive: false }), ["no signing key fingerprint"]);
});

test("another fingerprint beside the signing key passes when the text is not exclusive", () => {
  assert.deepEqual(fingerprintErrors(`${FINGERPRINT} ${OTHER}`, { exclusive: false }), []);
});

test("another fingerprint is refused, in any form", () => {
  const grouped = OTHER.match(/.{4}/g).join(" ");
  for (const form of [OTHER, grouped]) {
    assert.deepEqual(fingerprintErrors(`${FINGERPRINT} then ${form}`), [
      `fingerprint ${OTHER} is not the signing key`,
    ]);
  }
});
