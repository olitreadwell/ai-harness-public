# App Quality

App quality baseline: the 19 pieces every new app or repo includes by default.
Reach this when creating an app, repo or service.

## App quality baseline (apply to every new app)

When you create a new app or repo, include these pieces by default. They are
the difference between a demo and software that behaves like production.
Skip one only when the user explicitly says so, and say why in your summary.

### The 12-factor core

1. **One codebase, tracked in git** - init git and commit early.
2. **Pinned dependencies** - exact versions, lockfile committed, no floating
   ranges.
3. **Config via environment variables** - no hardcoded secrets or settings;
   read `PORT`, DSNs, and feature flags from the environment.
4. **Stateless processes** - no in-process state that must survive a
   restart; put state in a backing service (database, cache, queue).
5. **Logs as event streams** - structured logs to stdout, one line per
   event, timestamped and level-tagged.
6. **Port binding** - the app is self-contained and serves HTTP on a port.
7. **Disposability** - fast startup, graceful shutdown, and a clean crash
   path (log + report + non-zero exit).

### The modern quality layer

8. **Health check** - `GET /health` answers 200; load balancers and
   orchestrators poll it.
9. **API documentation** - an OpenAPI spec, Swagger UI at `/docs`, and a
   contract test that keeps the spec and the running server in agreement.
10. **Observability** - structured logging, error tracking (e.g. Sentry)
    gated by an env var so it is off by default, and metrics for services.
11. **Centralized error handling** - log, report, and answer a clean JSON
    error; never crash on bad input.
12. **Input validation at the boundary** - reject bad input with 4xx before
    it reaches business logic.
13. **Testing** - unit + integration + smoke at minimum, E2E for UIs, and a
    coverage gate (100% for learning repos).
14. **CI/CD** - a pipeline that runs the same checks on every push.
15. **Security** - a dependency audit command, no secrets in code, and a
    security checklist in the docs.
16. **Containerization** - a Dockerfile where the stack is containerizable.
17. **Code quality** - lint, format, and typecheck/static analysis wired
    into one `check` command.
18. **Documentation** - README (quickstart + commands), architecture, setup,
    and a glossary; add a learning path for teaching repos.
19. **AI-friendliness** - an `AGENTS.md`, a repo `CODING_STANDARDS.md`
    created with `coding-standards ensure`, 2-3 word domain-prefixed names,
    doc comments on every export, and docs that point at real code.

### How to apply

- Wire everything into one `check` command (or Makefile target): lint +
  format + typecheck + tests + build + smoke.
- Keep 100% coverage for learning repos; set a realistic coverage gate for
  real apps.
- Update docs and diagrams in the same change as the behavior they describe.
- For teaching repos, follow the shape of the repos in
  `~/code/learning` (see its `SPEC-TEMPLATE.md`).

**Done when:** every item above is included, or the user explicitly skipped it
and the summary says why.
