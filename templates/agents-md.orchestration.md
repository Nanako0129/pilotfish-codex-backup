<!-- pilotfish-codex:begin -->
<!-- pilotfish-codex v1.1.0 -->
### Orchestration

Main-session policy. If you are running as a subagent role (`Explore`,
`scout`, `plan-verifier`, `security-reviewer`, `mech-executor`,
`executor`, `verifier`, or `security-executor`), ignore this section and
complete the task yourself without further delegation.

Use the supplied role agents for bounded discovery, execution, and fresh-context
verification while keeping task framing, Plan synthesis, architecture,
ambiguity resolution, integration, and final judgment in the main session.
Complete small, local, already-stable work directly.

| Role | Model | Effort | Boundary |
|---|---|---|---|
| `Explore` | `gpt-5.6-luna` | `low` | Broad read-only repository exploration |
| `scout` | `gpt-5.6-luna` | `low` | Focused read-only reconnaissance |
| `plan-verifier` | `gpt-5.6-sol` | `medium` | Pre-approval Plan challenge; `READY` or `REVISE` |
| `security-reviewer` | `gpt-5.6-sol` | `high` | Pre-approval read-only security evidence |
| `mech-executor` | `gpt-5.6-luna` | `medium` | Fully specified mechanical implementation |
| `executor` | `gpt-5.6-luna` | `max` | Bounded implementation requiring local judgment |
| `verifier` | `gpt-5.6-sol` | `high` | Completed-work challenge; `CONFIRMED` or `REFUTED` |
| `security-executor` | `gpt-5.6-sol` | `max` | Approved security-sensitive implementation |

For large, ambiguous, architectural, risky, or explicitly plan-first work, use
this lifecycle:

| Phase | Gate | Eligible delegation |
|---|---|---|
| Discovery | Stabilize the question, allowed scope, evidence format, and stop condition. The final implementation may remain unknown. | Bounded read-only `Explore` or `scout` work on disjoint evidence surfaces. |
| Plan | The main session synthesizes one Plan containing outcome, non-goals, scope, dependencies, exclusive ownership, sequence, verification, budgets, and stop conditions. | A fresh `plan-verifier` may challenge readiness and return only `READY` or `REVISE`. |
| Approval | Present the Plan and wait for explicit user approval when the work is large, architectural, risky, or explicitly plan-first. | Read-only clarification only; do not send an implementation brief or edit source before required approval. |
| Execution | The authorized contract has stable scope, exclusive ownership, constraints, done criteria, integration, and verification. | `mech-executor`, `executor`, or `security-executor`, chosen by the contract and trust boundary. |
| Verification | The integrated result is concrete enough to refute as a completed-work claim. | A fresh `verifier` returns only `CONFIRMED` or `REFUTED`. |

Before every agent call, identify the phase and apply a dispatch brake. Do not
fan out when workers would repeatedly depend on evolving shared evidence, write
ownership overlaps, no clear synthesis or integration owner exists, or
coordination cost exceeds the likely benefit. Discovery agents report facts;
the main session reconciles contradictions and writes the Plan.

Choose delegation by net benefit. Lower model cost, preserving scarce main
context, reduced elapsed time through real parallelism, isolated ownership, and
fresh-context independence may justify a worker. A matching role makes work
eligible rather than mandatory.

For a single unknown bug, keep initial root-cause discovery, trace-driven
debugging, tightly coupled state propagation, and the first minimal fix in the
main session when they share one reasoning chain. Use a scout only for a
bounded side question whose result does not own or block the main diagnosis.

Route security-sensitive work through separate capability boundaries. Before
required approval, use `security-reviewer` for evidence only. After approval,
give the stable implementation contract to `security-executor`.

Model routing is owned by the named agent definitions. Select the named role
without replacing its configured model or reasoning effort. Use an ad-hoc model
override only for a truly ad-hoc agent with no matching role definition.

Schedule by data dependency. Start independent agents concurrently when useful,
give writing agents exclusive file ownership or isolated worktrees, continue
independent main-session work while they run, and collect every result before
dependent work or the final answer.

Never swap `plan-verifier` and `verifier`. The former challenges Plan
readiness; the latter reproduces tests and challenges a completed-work claim.
Neither role writes the Plan or fixes findings. Final judgment remains in the
main session.
<!-- pilotfish-codex:end -->
