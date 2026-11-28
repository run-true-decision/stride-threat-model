# Finding template

| Field | Fill in |
| --- | --- |
| ID | Stable identifier. Never reuse it for a different condition. |
| Requirement and boundary | Reference the ids from the pinned design. |
| STRIDE category | Name the applicable prompts. |
| Condition and consequence | Describe the failure and its effect in defensive terms. |
| Expected control | State what must hold, including where it is enforced. |
| Evidence | Record class and precise reference. Say what it supports and what remains unverified. |
| Response and state | State the intended action and whether the issue is open or resolved for this evidence scope. |
| Owner and next check | Name an owner or write `owner needed`. State a concrete next action and the evidence that would answer it. |

Evidence classes used by the ledger:

| JSON value | Meaning |
| --- | --- |
| `static_source_or_design` | Inspected source or design at a named baseline. A design describes intent. |
| `inspected_test_assertion` | Read the assertion and its inputs. It may never have run. |
| `executed_check` | A check ran; capture baseline, scope and result. |
| `deployed_evidence` | An authorized observation tied to a named deployment and time. |
| `owner_decision` | A recorded decision by an authorized owner. It sets policy or disposition. |

Multiple classes may support one decision. Neither a source claim nor an owner decision verifies runtime behavior by itself.
