# techzie-ideas

Local CLI tool that generates YouTube video ideas for @techziechannel using Claude AI.

## Setup

### 1. Install

```bash
cd techzie-ideas
pip install -e .
```

Requires Python 3.11+. Uses `anthropic`, `click`, `questionary`, and `rich`.

### 2. Set your API key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Add that line to your `~/.zshrc` or `~/.bashrc` to persist it.

### 3. Initialize storage

```bash
techzie-ideas init
```

Creates `~/.techzie/` with empty `history.json`, `pinned.json`, and `rejected.json`.

---

## Usage

### Generate ideas

```bash
techzie-ideas generate
```

Walks through 6 interactive prompts, samples a random constraint combination, calls Claude, and renders 3 polished ideas.

```bash
techzie-ideas generate --chaos     # double wildcards, drop one constraint — for weird ideas
techzie-ideas generate --verbose   # also prints the full prompt sent to Claude
```

### Browse history

```bash
techzie-ideas history              # last 20 ideas with timestamps and idea IDs
techzie-ideas history --search "Studio Display"  # keyword filter
```

### Act on ideas

```bash
techzie-ideas pin <idea_id>        # mark "in production"; future gens avoid similar
techzie-ideas reject <idea_id>     # mark as bad; future gens use it as an anti-example
```

`idea_id` values are shown at the bottom of each generated idea card and in `history`.

---

## How ideas vary run-to-run

The tool has six mechanisms to prevent repetition:

1. **Combinatorial sampling** — 12 angles × 12 formats × 6 timeliness × 8 emotional hooks × 7 pillar blends × 8 wildcards ≈ 387K distinct constraint combinations before Claude's own creativity
2. **Random seed per run** — logged in history so you can reference a specific run
3. **20-idea exclusion window** — every generation tells Claude the last 20 titles + theses and instructs it not to repeat topic or angle
4. **Rejected-pattern learning** — rejected ideas become explicit anti-examples in future prompts
5. **Brain-dump variation** — your free-text input is fresh raw material every run
6. **Chaos mode** (`--chaos`) — doubles wildcards and drops one constraint as an escape hatch when normal output starts to feel samey

---

## Design choices

- **Model**: `claude-sonnet-4-6` — best balance of speed and output quality for structured creative tasks.
- **Retry policy**: one automatic retry on API error (not a loop — avoids hanging on genuine outages).
- **JSON parsing**: Claude is instructed to return bare JSON; the client defensively strips Markdown code fences before parsing and raises a clear error on malformed responses rather than silently truncating.
- **Storage**: flat JSON files in `~/.techzie/` — no database, no migrations, easy to inspect or edit by hand.
- **Idea IDs**: UUID v4 per idea, assigned at save time. Short form (first 8 chars) shown in the UI.
- **Seed reproducibility**: pass `TECHZIE_SEED=<n>` environment variable to replay a specific sampling result.
