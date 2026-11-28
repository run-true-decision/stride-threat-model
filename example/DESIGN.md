# Loomleaf: change a card caption

**Baseline ID:** LOOM-D1. This is a fictional design. Nothing is deployed.

## Decision and scope

Loomleaf is a shared sketch-card service. This design covers changing the caption on an existing card and recording the outcome. It excludes reads outside the update response, account recovery, card creation, ownership transfer, background tasks and privileged support access.

| Tenant | Member | Card | Stored owner |
| --- | --- | --- | --- |
| Fern Arcade (TEN-F) | Iva Rell (MEM-I) | CARD-PETAL | MEM-I |
| Pebble Studio (TEN-P) | Tavi Moss (MEM-T) | CARD-RIND | MEM-T |

Each tenant has additional ordinary members. Tenant and member IDs are invented labels, not addresses or credentials.

## Policy

- **REQ-ID:** The caption service accepts only an authenticated, active session. It obtains the tenant and member from verified session context. Request content cannot choose either identity.
- **REQ-WRITE:** Only the active member who owns the card in that same tenant can change its caption. The store must require the card ID, tenant match, owner match and expected revision in the same conditional write. Tenant ID and owner are immutable in this feature. Validation allows only caption and expected revision in the request body. An owner can edit their own card. A different member of that tenant or any member of the other tenant cannot edit it.
- **REQ-OUT:** Unknown, foreign and same-tenant non-owned cards produce the same generic unavailable response. A stale revision may be reported as a conflict only after ownership has been established. Responses never disclose another member's card content or ownership.
- **REQ-AUDIT:** A successful change and its review event commit together. The event records the decision, tenant, member, card and new revision. It omits the caption. Service writers cannot change recorded events. The design has no retention period yet.
- **REQ-CAP:** Caption updates from one tenant must not prevent another tenant from making progress. Capacity limits, fairness and measurement thresholds are undecided.

## Assets and trust boundaries

Assets: caption content, authoritative identity, stored tenant and owner, revision, audit event history and shared write capacity.

| Flow | Boundary | Data and trust change |
| --- | --- | --- |
| F1: member client → caption service | B1: client to service | Card ID, caption, expected revision and session reference cross into the service. The verified session supplies tenant and member. |
| F2: caption service → record store | B2: service to storage | One conditional update, its row count and resulting revision. The store contains both tenants, so the conditional write enforces their logical isolation. |
| F3: caption service → member client | B1: service to client | Success and new revision, a permitted revision conflict, or a generic unavailable result. |
| F4: caption service → audit store | B3: write authority to event custody | The successful decision and its attribution pass into append-only custody in the same storage transaction as F2. |

## Assumptions to check

The session verifier can reject inactive members on each write. The record and audit stores can share the transaction. Only the service can write captions through this design. None of these assumptions is implementation or deployment evidence.
