# Loomleaf caption change: Mode 1

**Decision:** Decide whether to carry the owner-only caption edit into implementation design. Carry it forward for design work, with response, audit and capacity details still open. No release decision is made.

**Pinned baseline:** [DESIGN.md](DESIGN.md), LOOM-D1, SHA-256 `481c94e78b521e62ae4060f3839001cc1770c3347a411cd8d4135c2b31a8811e`.

**Scope:** Caption update, response and audit event for Fern Arcade and Pebble Studio. The design excludes other reads, recovery, creation, ownership transfer, background tasks and privileged support. Preserve the caption, verified identity, stored ownership, revision, attribution and shared write capacity.

**Flows:** F1 enters the service with a member session reference. F2 attempts a conditional write to the shared record store. F3 returns only the permitted result. F4 records the successful change in audit custody. B1 separates client and service, B2 service and storage, and B3 caption write authority and audit custody.

**Assumptions:** The service checks session activity per write; the two storage effects can share a transaction; only the service writes captions. Ask the feature owner for design confirmation, then check implementation evidence when it exists.

## Boundary questions

| Boundary | Spoofing | Tampering | Repudiation | Information disclosure | Denial of service | Elevation of privilege |
| --- | --- | --- | --- | --- | --- | --- |
| B1 / F1, F3 | Is caller identity verified? M-01 | Can the body set protected fields? M-02 | Where is the actual change attributed? See B3, M-05. | Do failures reveal another card? M-03 | Can one tenant delay another? M-06 | Can a non-owner act as owner? See B2, M-04. |
| B2 / F2 | Does storage use the verified identity? M-01 | Can revision or ownership checks be bypassed by separation from the write? M-04 | Does the committed write always have a review event? M-05 | Are storage results limited before returning outside? See B1, M-03. | Is store progress shared without isolation? M-06 | Does the write require both membership and ownership? M-04 |
| B3 / F4 | Is the recorded actor authoritative? M-05 | Can the caption writer alter the event history? M-05 | Is attribution available when needed? M-05 | Does the event carry the caption or lack approved access limits? M-07 | Is audit able to keep up without blocking all tenants? M-06 | Can write authority also manage audit custody? M-05 |

## Findings and checks

All current evidence is **static source or design**, specifically the named clause of DESIGN.md. All findings remain open at implementation level. Owners below are fictional roles.

| ID | Boundary / rule | Failure and consequence | Expected control | Evidence and limit | Owner and next check |
| --- | --- | --- | --- | --- | --- |
| M-01 | B1, B2 / REQ-ID | Wrong or inactive identity is treated as valid. | Resolve active member and tenant only from verified context per write. | REQ-ID and Assumptions: intent only. | Session owner: confirm the activity and identity contract. |
| M-02 | B1 / REQ-WRITE | Client input changes a protected field. | Allow only caption and expected revision; keep owner and tenant immutable. | REQ-WRITE: input policy only. | Feature owner: inspect the future input validation assertions for denied fields. |
| M-03 | B1 / REQ-OUT | A response reveals that another person's card exists. | Keep unavailable outcomes equivalent, including externally visible metadata. | REQ-OUT: generic result specified; metadata equivalence unverified. | Response owner: specify equivalent status, body shape and metadata; define permitted conflict response. |
| M-04 | B2 / REQ-WRITE | An unauthorized or stale write changes a caption. | Require card, tenant, owner and expected revision in one write. | REQ-WRITE: required; no implementation evidence. | Storage owner: inspect the future write predicate and assertions for owner, same-tenant non-owner, other tenant and stale revision. |
| M-05 | B3 / REQ-AUDIT | A change cannot be attributed or its history can be altered. | Commit attributable append-only evidence with the update and define retention. | REQ-AUDIT and Assumptions: intent only; retention undecided. | Audit owner: decide retention and inspect the transaction and event custody contracts. |
| M-06 | B1, B2, B3 / REQ-CAP | Work from one tenant stops another tenant's updates. | Bound shared work and define a per-tenant progress target. | REQ-CAP: requirement only; no policy or measurements. | Capacity owner: propose limits and acceptance thresholds across all three boundaries. |
| M-07 | B3 / REQ-AUDIT | The event contains caption data or reaches unauthorized readers. | Omit the caption and restrict event access to designated roles. | REQ-AUDIT specifies omission; reader policy is absent. | Audit owner: define reader roles and verify future event fields. |

**Validation:** The table covers the three named boundaries and all six prompts. The policy says what should happen. It does not demonstrate that a system enforces it.
