# Debugging

Debugging: diagnostic discipline for a failure, a repeated fix, or an
unfamiliar destructive command. Reach this when behaviour does not match
expectations or a fix fails twice.

## Diagnostic discipline (anti-thrash)

Trigger: behavior does not match expectations, a fix fails twice, or you are
about to run a destructive or state-changing command on unfamiliar tooling.

- Write verified facts before hypotheses. Run one discriminating test per
  hypothesis. Use a plan for any multi-step task. Change strategy after 2
  failed attempts instead of retrying.
- Read the tool's help or source and the governing skill docs first. Before
  any destructive command (clear-cache, rm, delete, force, uninstall), read
  exactly what it removes.
- Claim completion only with ground truth: a screenshot, log line or user
  confirmation. "Should be visible" is not "visible".
- When the user reports an inference is wrong, re-verify from their side.
  Their report is ground truth. Restore the known-good state before exploring
  alternatives.
- Before a command, state its blast radius: could it delete or corrupt state
  outside its stated purpose?
- For every claim, have one verifiable piece of ground truth.

Load `~/.agents/skills/debugging-and-error-recovery/SKILL.md` on any unexpected
failure, `~/.agents/skills/doubt-driven-development/SKILL.md` before
non-trivial claims about system state, and
`~/.agents/skills/browser-testing-with-devtools/SKILL.md` for signed-in browser
work.

**Done when:** the failure has a verified fact, one discriminating test per
hypothesis, a strategy change after two failed attempts, and a fix proved by
ground truth rather than "should work".
