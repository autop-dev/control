# Research: Simplify console chat controls

Date: 2026-10-13. Local repository inspection only; no external technical assumptions needed.

1. Decision: reuse the shell account group and NewChatButton. Evidence: web df29cbf2d4427d8b5edab397949bffc21b23f19e App.tsx, ChatControls.tsx and shell.css. Rationale: existing desktop header and phone account row already locate the username. Rejected: a new navigation service, globally fetching projects, or rebuilding the header.
2. Decision: hide the picker after a person message exists, preserving model state/routing. Evidence: Chat.tsx and AuthoringSession.tsx already select and submit models; ATC v1_authoring message route resolves body.model or session.model. Rationale: empty sessions still need an initial choice, while retry after an accepted message should not expose it. Rejected: hiding based solely on a session id or changing the API.
3. Decision: input-specific wrapper for compact Send/Stop, with a smaller visual surface and retained hit area. Evidence: both forms already have a textarea, action row and accessible button; chat.css overrides desktop/phone sizes. Rejected: positioning against the full form, which would make errors and hints displace the button.
4. No new technology selection or unresolved technical research question; existing framework and tooling are retained.

5. Revision evidence: web df29cbf2d4427d8b5edab397949bffc21b23f19e src/components/ChatHistory.tsx:15 renders Recent chats as a separate paragraph; src/styles/chat.css:13 styles its class, with no other source/test occurrence found. Remove both while retaining the existing Chats heading and mobile summary. This is the user-requested scope addition; rejected alternative and retained behavior are in D048-5. No additional research uncertainty.
