# Prompt Logging Guide — SkillSwap Street

To keep an auditable engineering log across our 3-person team, every AI-assisted coding session must log prompts to `Prompt History/`.

## Team Logbooks
- `Prompt History/MK.md` — **MuhammadMaaz Kole** (Principal Architect / Full-Stack Lead)
- `Prompt History/RJ.md` — **Rashmi Jiddi** (Frontend & UX Lead / Localization)
- `Prompt History/AK.md` — **Mohammed Arsh Kotwal** (AI Engineering / QA & Demo)

## How to Log Automatically
Both `.cursorrules` and `.antigravityrules` are configured in the project root. Whenever you start a session:
1. Mention your initials (`MK`, `RJ`, or `AK`) in your prompt.
2. On every turn that creates or modifies code, config, or docs, append an entry to the matching `.md` file using the structured format below.

## Structured Entry Format
```markdown
## [YYYY-MM-DD HH:MM] | Entry #XX — Workflow Stage / Task Title

- **Timestamp:** YYYY-MM-DD HH:MM
- **Author:** <Name (MK | RJ | AK)>
- **Workflow Stage:** <Stage / Feature Name>
- **Prompt/Instruction:**
  <Exact verbatim prompt or instruction>
- **Files Created/Modified:**
  - `path/to/file` — summary of change
- **Test/Verification Result:** <pytest / npm run build / live verification output>
```
