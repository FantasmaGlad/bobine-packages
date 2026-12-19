#!/usr/bin/env bash
set -euo pipefail

test -f bobine.gpg
fingerprint=$(gpg --with-colons --import-options show-only --import bobine.gpg | awk -F: '/^fpr:/ { print $10; exit }')
echo "Detected fingerprint: $fingerprint"
test "$fingerprint" = "B77D96D72F84F36ACAA3F8729CBF497D829EE15A"

test -f index.html
test -f fr/index.html
test -s assets/site.css
test -s favicon.ico
for f in CNAME .nojekyll robots.txt sitemap.xml llms.txt fr/llms.txt; do test -f "$f"; done
grep -q "packages.bobine.fit" CNAME
for family in debian fedora arch; do test -s "$family/index.html"; done
