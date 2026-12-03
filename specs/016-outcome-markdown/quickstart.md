# Quickstart: verifying feature 016

```bash
cd web
npm ci
npx playwright install chromium          # one-time
npm run lint
npm run typecheck
npm test
SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts   # writes screenshots/job-detail-1280x900.png and -390x844.png
```

Manual check against the stub: `npm run dev`, open `/jobs/j-long` with the Playwright API stub replaced by a local plane, or simply read the `job-detail` screenshots. A job whose latest attempt has

```json
{"ok": false, "run": {"result": "## Summary\n\n**Verdict:** request changes.\n\n- `src/api/client.ts` lacks the CSRF header\n- see [the run](https://ci.example.com/run/9)\n\n```sh\nnpm test\n```\n\n<img src=x onerror=\"alert(1)\"> [bad](javascript:alert(1)) ![pixel](http://t.example/p.gif)"}}
```

must show: a bold "Summary" paragraph (no heading element), bold "Verdict:", a two-item list with inline code, one link to `https://ci.example.com/run/9` opening in a new tab, a code block, the `<img …>` text literally, "bad" and "pixel" as plain text, and no image anywhere. The Status note and the attempts table keep showing their text with any `**` or backticks literally.
