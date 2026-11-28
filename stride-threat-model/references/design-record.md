# Design record template

Place a single baseline marker in the Markdown design file using this format:

```text
**Baseline ID:** FEATURE-D1.
```

Use a unique ID with uppercase letters, digits and hyphens. Record the SHA-256 of the finished design file in the model and review artifacts. Do not embed the design's own digest in the design file.

- Decision, decision owner and feature scope
- Explicit exclusions
- Actors and systems; which identity and authority each can assert
- Assets and their confidentiality, integrity and availability needs
- Requirements with stable IDs; include permitted and denied cases and the behavior when required context is missing
- Flows: ID, from, to, data, boundary crossed, who validates and where the result returns
- Boundaries: ID, change in trust or authority, control point
- Assumptions, supporting evidence if any, owner and confirming check
