# Otter Linux — Planning Library

**Status:** v1.0 planning set · December 2026  
**Target:** Otter Linux 1.0 “Riverbend”, October 2027  
**Master document:** [`../PLAN.md`](../PLAN.md)

This folder is the working detail behind the master plan. `PLAN.md` is the
short, complete story. These documents are the specs, checklists, and runbooks
that turn the story into work.

The project cannot build an ISO on the current machine. That is fine. Planning,
branding, website, tool prototypes, and this library are the work that can be
done now. The build machine is specified in
[`08-build.md`](08-build.md), and the first day on it is scripted in
[`16-runbook.md`](16-runbook.md).

## Reading order

### Understand the product

| Document | Answers |
|----------|---------|
| [`00-overview.md`](00-overview.md) | What is Otter, in one page? |
| [`01-product.md`](01-product.md) | Who is it for, what does success mean, what is out of scope? |
| [`02-identity.md`](02-identity.md) | Brand, mascot, palette, type, voice, theme deliverables |
| [`03-foundation.md`](03-foundation.md) | Base, kernel, desktop, filesystems, boot, hardware support |
| [`04-installer.md`](04-installer.md) | Calamares flow, partitioning, encryption, dual boot |
| [`05-desktop.md`](05-desktop.md) | Panel, defaults, app set, accessibility, first run |
| [`06-updates.md`](06-updates.md) | Updates, snapshots, rollback, channels, support window |
| [`07-the-dam.md`](07-the-dam.md) | Full CLI specifications for the five Otter tools |

### Build and ship it

| Document | Answers |
|----------|---------|
| [`08-build.md`](08-build.md) | Build machine, live-build pipeline, repos, signing, mirrors, CI |
| [`09-qa.md`](09-qa.md) | Test matrix, hardware fleet, performance budgets, release gates |
| [`10-security.md`](10-security.md) | Threat model, defaults, disclosure, supply chain, privacy |
| [`11-community.md`](11-community.md) | Docs, translations, governance, licensing, money |
| [`12-roadmap.md`](12-roadmap.md) | Phases, dates, dependencies, exit criteria |
| [`13-backlog.md`](13-backlog.md) | Task-level backlog with IDs and acceptance criteria |

### Execute it

| Document | Answers |
|----------|---------|
| [`14-risks-decisions.md`](14-risks-decisions.md) | Risk register, open decisions, decision-log format |
| [`16-runbook.md`](16-runbook.md) | Exact steps from a fresh Debian 13 install to a booted ISO |

## How to use this library

1. Read `00-overview.md` and `PLAN.md` first.
2. Before buying or building a machine, read `08-build.md`.
3. When the machine arrives, follow `16-runbook.md` top to bottom.
4. Work from `13-backlog.md`. Every task has an ID, a milestone, and a
   definition of done.
5. When a decision changes, record it in `14-risks-decisions.md` and update the
   affected spec. Do not let the plan drift silently.
6. If a detail here conflicts with `PLAN.md`, `PLAN.md` wins until the decision
   log says otherwise.

## Ground rules

- **A plan is not a promise.** Dates are targets. A release slips rather than
  ships untested.
- **One desktop, one installer, one app per job.** Scope is the main risk.
- **Everything is reversible.** No destructive action without a clear warning
  and a way back.
- **No telemetry, no accounts, no dark patterns.** This is not negotiable.
- **Public by default.** Plans, scripts, decisions, and build logs are public.
- **The current machine plans; the future machine builds.** Do not pretend
  otherwise in the website or release notes.
