## Context

`gitbatch` currently uses Simplified Chinese for all user-visible terminal output: status labels (`成功`/`失败`/`跳过`), operation summaries (`汇总：成功 N 个，跳过 M 个，失败 K 个`), operation descriptions, per-repository messages (`克隆成功`, `拉取成功`), configuration errors, repo selection errors, and the interrupt message. The README and usage docs are written in English but note "User-visible output uses Simplified Chinese by default."

The codebase is Python 3.10+, uses Click for CLI dispatch, and has less than 2K lines of source. The change scope is purely string-level—no architectural changes.

## Goals / Non-Goals

**Goals:**
- Change all user-visible output strings in the terminal from Simplified Chinese to English.
- Update existing test assertions to match the new English output.
- Update English docs (README.md, docs/usage.md) to describe English as the default output language.
- Keep Chinese documentation (README.zh.md, docs/usage.zh.md) as a localized translation.

**Non-Goals:**
- No i18n/l10n framework — not introducing configuration to switch language at runtime.
- No architectural changes to the output pipeline.
- No changes to the existing Chinese documentation beyond updating it to describe the new default behavior.

## Decisions

| Decision | Rationale |
|---|---|
| **Simple string replacement** — Change all strings in-place; no abstraction layer. | The codebase is small; a lightweight approach avoids over-engineering for a hypothetical future i18n need. |
| **No language configuration option** — No `--lang` flag, no `LANG` env var support. | The change's stated goal is to make English the single default. Adding a toggle would increase complexity, test surface, and documentation burden without clear benefit. |
| **Keep Chinese docs, but describe English behavior** — The `*.zh.md` files remain as translations. | Existing Chinese users still benefit from localized docs; the docs just need to describe the new product behavior accurately. |

## Risks / Trade-offs

- [Low] Existing users who relied on Chinese output may be disrupted — mitigated by the limited audience and the short, parseable nature of the output messages (key words like success/failed/skipped are universal).