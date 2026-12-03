# Chat controls UI contract

This is a presentation contract using existing state and calls, not a new API.

- Global account group: one New chat beside username on signed-in console pages; keep phone account row. Remove Console and the welcome/session-heading/history New chat duplicates.
- Navigation: project route id, else welcome project query, else no explicit project. Reuse `/chat` and its existing project fallback. New chat generates the existing fresh-draft query reset, preserves modified-link behavior and creates no session/message. No context is stored.
- Model lifecycle: welcome/direct empty session exposes Fable/Astra picker. No person message means unstarted, even if plane notes exist. Accepted person message hides picker for subsequent turns/reload. Refused initial send restores draft/choice; accepted-but-failed or cancelled turn stays started. Saved model and legacy route fallback remain as in the existing code.
- Input: textarea and Send/Stop share a positioned input surface; errors/hints remain outside that positioning context. Send visual surface 32×32 CSS pixels, target at least 44×44. Reserve text/caret space, preserve accessible name/focus, empty/busy guards and Enter/Shift+Enter/composition behavior.
- Remove the exact confirmation footnote on both surfaces. Proposal card review, confirm/discard, issue creation boundaries, retry/cancel, transcript/history and workspace scoping remain unchanged.
- History: remove the separate Recent chats subtitle and its unused style; retain Chats heading/mobile summary, conversation links, All conversations when applicable, loading/empty/retry states, polling and phone collapse behavior.
- Desktop/mobile proof: 1280×900 and 390×844, including long login, long input, ongoing and live-response state; no overlap or horizontal overflow.
