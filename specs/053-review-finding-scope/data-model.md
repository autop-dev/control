# Data model: one evidence key, no schema change

The per-PR pre-review round counter's evidence map (atc `gates.py`, `counters.evidence`) gains `blocking`: the latest round's BLOCKING finding lines, redacted and clipped to `PRIOR_CONTEXT_MAX_BYTES`, written with `head` when a verdict with blockers is recorded and cleared when the sequence resets. Existing keys (`head`, `approved`, `readied`, `declined`) and their transitions are unchanged. No migration.

The size budget is a runner-side value read per job from the packet's issue body (`## Size budget`, "upper bound <=N"; default 300). It is never stored on the plane. The over-budget outcome adds `note`, `lines`, `bound` and `findings` inside the job's free-form outcome.
