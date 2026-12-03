# Quickstart: validating the discovery surfaces locally

Run from a checkout of `autop-dev/landing` on the story's branch (base
`epic/025-landing-seo-aeo`).

## Prerequisites

```bash
npm ci
npx playwright install --with-deps chromium   # one-time
```

## Render the share image and logo (US1, and whenever the fixtures change)

```bash
node tests/make-images.mjs
# writes public/og-image.png (1200×630) and public/autop-logo.png (512×512)
```

## Run the gates

```bash
npm run test:site
```

Expected: every existing test still passes; the story's new tests (named in
`tasks.md`) pass; screenshots are written to `screenshots/` when
`UPDATE_SCREENSHOTS=1` is set, and inspected at 1280×900 and 390×844.

## Manual spot checks (any story)

```bash
# serve public/ the way the test server does, then:
curl -sI http://127.0.0.1:PORT/robots.txt | grep -i content-type     # text/plain
curl -s  http://127.0.0.1:PORT/sitemap.xml                            # five <url> entries after US6
curl -sI http://127.0.0.1:PORT/does-not-exist | head -1               # 404
curl -s  http://127.0.0.1:PORT/ | grep -o '<link rel="canonical"[^>]*>'
curl -s  http://127.0.0.1:PORT/ | grep -c 'application/ld+json'       # 4 after US2
curl -s  http://127.0.0.1:PORT/llms.txt | head -3
```

Structured data can be checked by pasting a page's JSON-LD into any schema
validator by hand; CI does not call third-party validators.

## End-to-end after the epic release (US7)

1. The epic release PR merges to `main`; CI deploys and byte-compares
   `index.html` with `https://autop.dev/`.
2. `curl -s https://autop.dev/sitemap.xml` lists five URLs;
   `curl -s https://autop.dev/robots.txt` ends with the `Sitemap:` line.
3. The operator verifies both consoles and submits the sitemap; both report
   five URLs processed. Record the date and counts in `DECISIONS.md`.
