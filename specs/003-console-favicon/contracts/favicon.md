# Console favicon contract

- `web/index.html` advertises the root-absolute `/favicon.svg` with SVG image type on root and direct console routes.
- A fresh GET `/favicon.svg` from the production build, including Firebase Hosting emulator rewrites, returns HTTP 200 and `Content-Type: image/svg+xml` (parameters allowed), with SVG XML rather than SPA HTML.
- The self-contained asset retains the pinned ATC tower's antenna, silhouette, contrasting cabin, gold `#ebc077` and charcoal `#121415`; minor geometry may be simplified for 16/32 px legibility. No remote resources or script.
- Direct `/signin`, `/projects`, and `/projects/p-alpha` loads and reloads retain the link and normal application shell with the existing API stub.

No API/schema/config/protocol contract changes or additional consumers.
