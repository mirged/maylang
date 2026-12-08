# Unified behavior implementation ledger

The target is the complete [unified behavior design](UNIFIED_BEHAVIOR.md).
This ledger distinguishes working implementation from proposed guarantees. No
row below implies a verified execution profile or independently checked proof.
The current supported language is documented in [BEHAVIOR.md](../internals/BEHAVIOR.md).

## Checkpoints and continuation

Commit and push focused, tested increments regularly. Merge their PRs after CI
passes. Preserve unrelated launch, licensing, distribution, and installer edits
already present in the working tree. Rebuild the cached compiler after compiler
changes with `sh compiler/rust/build.sh` before testing it.

Completed checkpoints:

- `c4e3233`, PR #67 (merged): shortest unknown-behavior diagnostic paths.
- `fc66f48`, PR #68 (merged): Float contracts and explicit pure pi/e primitive rules;
  local verification passed 82 checks and 55 native/LLVM scalar cases, including
  stage-2/stage-3 compiler convergence.
- `072f565`, PR #69 (merged): private scalar mutation and while-loop contracts, including
  empty control-flow blocks. Local verification passed 83 checks, 46 native/LLVM
  control-flow cases, and compiler-generation convergence.
- `e9b8e73`, PR #70 (merged): scalar core model and callable soundness obligations.
- `5f7d3d1`, PR #71 (merged): independent normalized behavior metadata in IR snapshots;
  local verification passed 84 checks, the full LLVM suite, repository checks,
  and stage-2/stage-3 convergence.
- `742fd75`, PR #72 (merged): finite/unknown rows in callable type operations;
  local verification passed 85 checks, the strict suite and compiler convergence.
- `21b3acc`, PR #73 (merged): closed named callable source contracts and all-source
  inference in callable mode; 54 native/LLVM callback cases, 86 verification
  checks, the full LLVM suite and source-bootstrap convergence passed locally.
  The current cached native compiler includes this work.

- `d6cd34e`, PR #74 (merged): runtime list type/index guards. Full/core list tags
  are validated before payload reads, append/pop are guarded and invalid indexed
  writes are rejected before writing; 90 native/core/LLVM cases pass. This adds
  no memory-safety profile or finite callable row inside a mutable container.
- Range loops: `for i: Int in a..b` and `a..=b` in checked functions, with an
  immutable body-scoped Int binding and effect-checked bounds. Other iterables
  remain unknown.

- Numeric conversions and rounding: `to_float`, `float`, `int`, `trunc`,
  `floor`, `ceil`, `round`, `sqrt` and `abs` have audited empty rows on one
  argument whose `Int` or `Float` type the behavior checker establishes itself
  (literals, annotated bindings, operators, call result types); anything else
  fails closed, including `int(true)`, which strict typing accepts. The
  scalar suite covers results, NaN/infinity/`-0.0` edges, faults, arity,
  argument effects, Bool/callable/Nil arguments and source, import, global and
  local shadowing (184 checks).

Decision (numeric faults): `int`, `trunc` and `abs` are admitted although they
can raise a catchable `arithmetic` fault ([#89](https://github.com/mirged/maylang/issues/89)).
`/` and integer overflow already raise the same fault inside `! pure`, and the
[core model](../internals/BEHAVIOR_CORE.md) excludes arithmetic failure from the
effect universe. The alternative, holding these back until an explicit failure
clause exists, would leave operators and primitives with different failure
treatment. The limit: a pure row says nothing about failure until typed failure
sets (design section 9) cover operators and primitives together.

- Scalar mathematics, comparison and truthiness: `sin`, `cos`, `tan`, `ln`,
  `log2`, `log10`, `exp` and `pow` have empty rows on Int or Float arguments
  (the `runtime/math.may` kernels and `rt_powf` never fault and always return
  Float); `**` is admitted when one operand is a Float; `min`/`max` need two
  arguments of the same established type; `bool` accepts Int, Float and Bool.
  Strict typing now gives `pow` a `Float` result instead of `Any`. Primitive
  rules declare an accepted type set per argument. The scalar suite has 318
  checks, including NaN, infinity and `-0.0` edges and per-argument effects.

Decisions (mathematics): `Int ** Int` stays unknown for now. The runtime used
to return a Float for a negative exponent while strict typing called the result
Int ([#140](https://github.com/mirged/maylang/issues/140)); it now raises an
`arithmetic` fault instead, so the result is always an Int and admitting it
follows the `/` decision (arithmetic faults stay outside effect rows). Mixed `min`/`max`
stay unknown because the result's type depends on the values. `bool` is
admitted as truthiness, which is `true` for every number, rather than as a
numeric test.

Active increment: close the scalar fragment. If-expressions and scalar `match`
need result types the argument check can establish; `cmp` and `clamp` compare
dynamic values and need accepted types; `Int ** Int` can be admitted now that #140 is fixed. After that, dependency step 2 (behavior IR and effect-bearing
function types) begins.

Ongoing invariant: callable effects must survive every assignment,
argument, return, substitution, and trust boundary; unannotated callable behavior
must remain unknown. Do not enable callback syntax with erased effect metadata.
The [core model](../internals/BEHAVIOR_CORE.md) records these rules and proof obligations.
Its source audit identified a concrete IR gap: `ir_program` omitted behavior
summaries from emitted-function snapshots. The IR-retention increment now copies
normalized rows and identities and tests them after frontend release and source
mutation, including missing/stripped summaries. This is not yet a behavioral link
interface. Closed callable source syntax, source-body discovery and boundary
checking now extend those type operations. Effect-polymorphic constraints,
captures and shared storage still need independent semantics/enforcement.

The list-guard increment now validates full/core list tags before payload reads,
checks byte-offset getter/setter alignment/range, and guards append/pop. Full
indexing now checks index types and rejects invalid assignments before writes.
The original `push(nil, 1)` dynamic case reproduced SIGSEGV with core dumps disabled;
the focused suite now passes 90 native/core/LLVM cases with controlled failures.
Portable failure fixtures are included in core emulation and native-loader CI.
This does not establish a memory-safety profile or a finite callable row inside
a mutable container. Raw pointer integrity, ownership and typed aliasing remain
separate requirements.

## Full design coverage

| Design area | Current evidence | Required implementation and acceptance evidence |
| --- | --- | --- |
| 3–5: behavior types, syntax, algebra | Scalar effect ceilings, recursive fixed points, while and Int-range loops, strict fail-closed fragment | Canonical behavior IR, all clause syntax, composition rules and formally specified safe fragment |
| 4.2, 4.4: polymorphism and subtyping | Closed callable rows, variance, generic value substitution and boundary rejection tests | Effect variables/constraints, generic body inference, captures/shared storage, and broader behavioral subtyping |
| 4.3: public sealing | Explicit per-function ceilings | Stable public interfaces and separate compilation; implementation changes cannot broaden sealed contracts |
| 6: authority and dependency security | Ambient/foreign operations remain unknown under contracts | Explicit scoped capabilities, attenuation, revocation, delegation, dependency ceilings and actual native sandbox containment |
| 7: information flow | No confidentiality/integrity guarantees | Independent label lattices, explicit and implicit flow, authorized declassification, sink construction, errors/logging/serialization tests |
| 8: ownership and protocol state | Scalar values only; existing GC is not an ownership proof | Ownership/borrowing model, alias/lifetime rules, typestate transitions, invariant preservation and terminal-state checks |
| 9: failures and recovery | Existing runtime failures are outside effect rows | Typed exposed failure sets, propagation/handling, cancellation semantics and recovery-policy validation |
| 10: transactions | No transactional guarantee | Defined local atomicity domain, rollback/commit, irreversible-effect barriers and explicit external compensation protocols |
| 11: resources and deadlines | No hard behavior quotas | Specified charging model, enforced meters/OS limits, quota domains, deadlines, exhaustion and adversarial tests |
| 12: structured concurrency | Task operations remain unknown | Child-task ownership, cancellation/join, sharing rules, lock order and stated scheduling assumptions |
| 13: determinism and replay | No deterministic/replay contract | Accounted nondeterministic boundaries, build identity, protected traces, divergence checks and failure-to-test conversion |
| 14: distributed protocols | No delivery or distributed consistency guarantee | Delivery/idempotency/order contracts, explicit uncertainty, failure injection and protocol-state validation |
| 15: supply/build/platform contracts | Existing toolchain metadata is not a behavior lockfile | Canonical contract digests, transitive authority diffs, build identities, provenance and target enforcement obligations |
| 16: unified enforcement architecture | Frontend effect pass and inspection reports | Behavior IR preservation through lowering/optimization/linking, runtime guards, capability broker and isolation supervisor |
| 17: standard library | print/time/clock/pi/e, numeric conversion/rounding and scalar mathematics rules; primitive audit in BEHAVIOR.md | Audited APIs, capability-based ambient facilities, precise callback/allocation/mutation/failure semantics |
| 18: developer experience | JSON summaries and minimal diagnostic paths | IDE behavior hover/tracing, authority/resource explanations, contract diffs and behavioral version compatibility |
| 19: reference applications | Small scalar behavior example | Secure isolated decoder, payment uncertainty, deterministic simulation and quota-limited API with end-to-end tests |
| 20: trust model | Supported fragment and exclusions documented | Auditable TCB, versioned assumptions, profile enforcement and policy for debug/replay/crash output channels |
| 21: normative laws | Partial effect-ceiling law within the scalar fragment | Independent conformance evidence for all fifteen laws; never infer security from annotations alone |
| 22: conformance | Negative suites, graph oracles and compiler convergence | Instrumented differential/property tests, adversarial OS tests, replay corruption tests and mechanized core proofs |
| 23: performance/usability | No behavior-specific overhead claim | Reproducible workloads, incremental summaries, bounded diagnostics and measured enforcement overhead |
| 24: unresolved decisions | Remain explicit in the design | Record decisions with semantics, alternatives, evidence and limits before relying on them |

## Dependency order

1. Complete the scalar fragment's control flow and primitive audit; keep tests
   and supported-scope documentation synchronized.
2. Specify a behavior IR and effect-bearing function types, then implement
   callback composition/subtyping and public interface sealing.
3. Build explicit authority APIs and native isolation. Introduce guarded results
   only with actual enforcement and adversarial boundary tests.
4. Develop ownership/state, information-flow and typed-failure rules against the
   safe core. Extend library contracts without permitting dynamic escape hatches.
5. Add resource domains and structured tasks; compose transactions, determinism,
   replay and distributed protocols on their actual enforcement boundaries.
6. Finish build/link/platform contracts, IDE explanations, reference applications,
   conformance proofs and measured performance across supported targets.

This order does not defer any design area out of scope. Changes to the order
must preserve prerequisite semantics and the design's honest guarantee levels.
