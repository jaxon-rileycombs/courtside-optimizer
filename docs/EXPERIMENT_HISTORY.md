# Organized experiments and scenario lifecycle

December 8, 2026. This correction supersedes the final audit's earlier assurances about scenario-library usability. The previous application remains recoverable at `courtside-v4-before-history` (92ba211).

## Coaching workflow

Strategy opens the latest coaching-strategy batch, with reference options and ranked cards scoped to that batch. It no longer enumerates every successful result ever created. Tabs separate Coaching strategies, Continuity, Sensitivity, Matchup comparisons and Saved plans. With no strategies yet, the initial saved plan is available.

Run strategies again with identical inputs: the existing completed batch is reused, with the same scenario IDs and no additional Gurobi solves. Changed player/configuration/context, model/data version, or sweep penalties create a separate batch. Incomplete/interrupted or uncertified batches are not reused. Explicitly saving a copy creates a Saved plan rather than another strategy/continuity experiment.

Open Experiment history to inspect older input sets, including opponent, horizon, time, workload rules, weights and player availability/caps/history. Five history entries are initially shown; Show older experiments reveals the next five. Select a batch to inspect/rank its own plans. Remove batch or clear that category's history, with confirmation; Restore last removed history reverses the last removal. Removal also repairs active/reference/comparison pointers. Restoring preserves original experiment chronology.

Compare across experiments is an explicit mode: expand a named experiment and check the individual plans to include. The reference selector and ranked cards contain only those checked plans. The first successful checked plan becomes the reference if the previous reference is outside the selection. Return to this experiment restores its batch reference. Different conditions remain conditional/unranked under the existing comparison rules. Court comparison options likewise use the active batch plus explicitly selected cross-experiment plans.

Changing reference, history view, comparison selection, names or removing history no longer replaces pending coaching inputs. A separate input revision controls reloading the coach's draft; ordinary metadata revisions only finish the pending request. Explicit opening/resetting/solving/recording remains an input operation.

## Preservation and limits

The underlying Gurobi model, current basketball dataset, coefficient calculations, feasibility checker, common-reference evaluation formula and ranking criteria are unchanged. Batch rankings apply that same ranking function to the selected candidate set, so rank numbers and Pareto flags describe the visible experiment rather than hidden library entries.

Existing in-memory libraries migrate without deleting results. Legacy strategy batches are recognized by their shared generation-event ID and preset names; continuity/sensitivity/matchup group IDs remain separate. Other old records become Saved plans. Ambiguous old entries are retained rather than guessed or silently deduplicated. Newly generated experiments use explicit batch metadata and versioned input fingerprints.

History remains session-scoped; browser refresh does not restore a database of previous experiments. The UI explicitly states this and retains scenario JSON export. Last-removal recovery is also session-scoped and covers one removal operation. This change does not introduce shared cloud storage or automatic live data.

## Verification

57 Python tests pass, including seven new lifecycle regressions: repeated strategies reuse without calling the solver; changed inputs preserve separate batches; continuity stays separate and can be intentionally compared; removal/restore; metadata versus input revisions; saved copies lose experiment-only tags; interrupted runs are not reused. Ten frontend numerical tests pass. The 35-scenario mathematical audit also passes.

Local browser checks verified nine strategy reference options retain identical IDs after a repeated run; continuity does not enter those default options; changed Shooting weight creates a second history batch with nine scoped options; a pending weight of 5 survives reference selection; removal/recovery controls exist and removal works; explicit comparison contains only Entry penalty 0 and Balanced. No application console error was observed. A removal-selection edge case found during that pass was corrected before deployment.
