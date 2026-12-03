# Data model

No schema or wire changes. Existing project context comes from console routes/query and existing welcome resolution. Existing conversation messages determine whether any person message has been accepted; plane-only notes do not start a conversation for picker visibility. Existing nullable conversation model retains Fable/Astra selection; legacy null keeps existing route-default behavior. Draft and unsubmitted choice stay component-local. No persistent browser state.

Transitions: empty -> first post in flight (busy, choice disabled or hidden) -> accepted person message (picker absent); refusal -> empty (draft and choice restored). Turn failure/cancellation after acceptance leaves the conversation ongoing. New chat navigates/reset welcome without a mutation.
