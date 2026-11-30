# Historical owner regression launch policy (isolated candidate)

The current original Windows V1421 retry (46525576831) runs alongside
the old fast-owner-startup regression (46525576858, job 142231926505).
The latter is automatically launched by any native_recomp source push,
even an unrelated original-free change. It repeats earlier original
startup checkpoints rather than advancing the current frontier.

On this experimental branch only, four legacy report/arena/IRQ
workflows retain push-triggered original-free tests but require explicit
manual workflow_dispatch for their private original jobs. The broad
continuous-startup synthetic job remains automatic; its full original
suite remains manual, and its fast original suite now requires the
explicit [legacy-fast-owner-run] commit marker. No jobs, source tests,
private input authentication or cleanup steps are removed. Current
V1421 and successor owner workflow authorizations are unchanged.

This is a candidate scheduling policy, not a runtime fix. It does not
cancel in-progress workflows or guarantee that all other historical
owner triggers across the repository have been gated. Promote only
after current owner execution and the original-free gate checks have
completed, with a branch lease. The motivation is to let new source
changes be validated without accidentally scheduling these five older
owner jobs; manual regression capability remains available.

The first isolated Windows source test caught that the historical fast
suite originally ran independently of synthetic-startup. Add that
explicit dependency as well as the request marker, so a failed source
check cannot initiate original execution. This deliberately serializes
an explicitly requested historical regression behind source tests;
ordinary source pushes still skip it. The current native Windows
owner workflow remains unchanged.


## Prospective primary push inventory

The five gated historical jobs are not a complete repository census.
Before promotion, the isolated source matrix now fetches only the
current primary repository source tree, computes the candidate-vs-primary
changed path set, and inventories all potentially matching push
workflows. It conservatively overmatches glob syntax and does not
subtract exclusions. Private input and staging hints plus gate
categories are review aids, not authorization or an exhaustive proof
of private behavior. Ordinary workflow names and fixed job/category
labels are printed, never game inputs or secret values. The actual
inventory must be reviewed before a primary push.
