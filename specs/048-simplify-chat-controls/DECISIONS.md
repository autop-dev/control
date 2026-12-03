# Decisions — 048 simplify chat controls

## D048-1 — One bounded presentation story (2026-10-13)

Choose one standalone P2 feature issue in web with a 240-line production-code upper bound and eight tasks. Existing main snapshot already supports chats, model selection, persistence and failure recovery. Rejected: an epic for independent cosmetic sub-tasks, a backend change, or an invented issue dependency. No breaking contract and no human-only step.

## D048-2 — Global entry preserves current layout/context (2026-10-13)

Place New chat immediately beside login in the existing global account group, including the phone account row. Reuse route/query project context, otherwise welcome fallback. Remove its three duplicate chat placements but keep existing project-list/closed-session recovery actions. This interprets the user's relocation request. Rejected: keeping redundant buttons, a new remembered-project preference, or rebuilding the shell.

## D048-3 — Start is first accepted person message (2026-10-13)

Show the picker on welcome and direct empty conversations; hide after any accepted person message. Keep saved model and legacy default behavior. A failed request before acceptance restores draft/choice; failed or cancelled model work afterward does not restore the picker. Rejected: session-id-only hiding, which removes choice for direct empty sessions, and per-turn model changes in the UI. Backend model capabilities remain unchanged.

## D048-4 — Small visual control with usable target (2026-10-13)

Choose 32×32 CSS-pixel visible Send and at least 44×44 target inside the input lower right, reserving text space. These dimensions are authoring assumptions, not user-provided measurements. Keep Stop at the same position. Remove the two exact footnotes while retaining review/confirm/discard. Rejected: shrinking the hit area, overlapping typed text, or interpreting removal of explanatory copy as permission to skip confirmation.

## D048-5 — Remove the redundant history subtitle (2026-10-13)

The person revised the discarded proposal to also remove Recent chats. Remove the separate paragraph in ChatHistory.tsx and its unused chat.css rule; preserve Chats heading/mobile summary, history links, polling and loading/empty/retry states. Rejected: removing the whole history section or its heading, and creating another story for this adjacent presentation edit. The existing 4–10-line ChatHistory and 35–65-line CSS estimates cover these two additional one-line deletions; the combined upper bound remains 240. Add S1.8/FR-008 and named regression coverage in T005, with responsive proof in T007.

## D048-6 — Project context beside chat content and model (2026-10-15)

Interactive follow-up: show the existing selected project's name as a subtitle
on each right-panel conversation link; move the new-chat project selector into
the composer beside Model, allowing wrapping on phones and disabling it during
send. Remove Chat's navigation border-radius override so its active underline
matches other entries. Rejected: another header-only project label, keeping the
picker remote from Model, and changing history/API scope. This explicitly
extends the earlier story's project-picker exclusion at the operator's request.
