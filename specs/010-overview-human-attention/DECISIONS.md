# Decisions: Overview human attention

## 2026-10-03 — Human escalation block on Overview only

The operator confirmed “Overview only, P2 fix” and approved this follow-up issue. Remove Project detail's duplicate block and unused dedicated escalation resource; retain workspace Overview attention. This supersedes spec006 S6.1's Project detail escalation placement after that epic releases; all other project/board/queue design requirements remain.

Rejected alternative: keep duplicate blocks or move Project detail's block earlier. Both contradict the operator's requested single surface.

## 2026-10-03 — Reuse existing safe GitHub target destination

Use unchanged targetUrl/GitHubLink for displayed target references. Existing canonical /issues/N is documented to redirect PR targets; malformed references remain text. No related PR discovery.

Rejected alternative: introduce a PR discriminator, GitHub lookup or guessed /pull destination. Escalation carries only a repository/number target; extra classification expands API/network scope and can misclassify issue references.

## 2026-10-03 — Follow the completed console-design release

Block the new standalone P2 fix on autop-dev/control#1, whose web#14 and web#16 work enters epic/006-console-design before its final main release.

Rejected alternative: block only on web#14/web#16. Their closure into the integration branch does not ensure main has the final design; later release could overwrite the fix. Existing issues and pinned specs remain untouched.
