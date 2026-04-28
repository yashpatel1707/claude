from techzie.identity import CHANNEL_IDENTITY
from techzie.ingredients import SampledIngredients


def build_prompt(
    user_inputs: dict,
    ingredients: SampledIngredients,
    recent_ideas: list[dict],
    rejected_summaries: list[dict],
) -> str:
    sections = []

    # 1. Channel identity
    sections.append(
        "## CHANNEL IDENTITY\n\n" + CHANNEL_IDENTITY
    )

    # 2. Creator inputs this session
    ui = user_inputs
    sponsor_line = ui["sponsor_context"]
    if ui.get("sponsor_brand"):
        sponsor_line += f" — brand: {ui['sponsor_brand']}"
    if ui.get("sponsor_product"):
        sponsor_line += f", product: {ui['sponsor_product']}"

    inputs_block = f"""\
## THIS SESSION'S INPUTS

Brain dump: {ui['brain_dump']}
Energy level: {ui['energy']}
Production budget: {ui['production_budget']}
Sponsor context: {sponsor_line}
Avoid: {ui.get('avoid') or 'nothing specified'}"""
    sections.append(inputs_block)

    # 3. Sampled constraints
    wildcard_str = "\n  - ".join(ingredients.wildcards)
    constraints_block = f"""\
## CREATIVE CONSTRAINTS FOR THIS GENERATION

Generate within ALL of these constraints:
- Angle: {ingredients.angle}
- Format: {ingredients.format}
- Timeliness: {ingredients.timeliness}
- Emotional hook: {ingredients.emotional_hook}
- Content pillar blend: {ingredients.pillar_blend}
- Wildcard(s):
  - {wildcard_str}

Respect any locked choices above — they reflect the creator's explicit preference for this run."""
    sections.append(constraints_block)

    # 4. History exclusion
    if recent_ideas:
        idea_lines = "\n".join(
            f"  - \"{idea['title']}\" — {idea['thesis']}"
            for idea in recent_ideas
        )
        exclusion_block = f"""\
## RECENT IDEAS — DO NOT REPEAT

The creator has already generated these ideas. Do NOT produce anything similar in topic OR angle. The viewer would notice repetition.

{idea_lines}"""
        sections.append(exclusion_block)

    # 5. Rejected patterns
    if rejected_summaries:
        reject_lines = "\n".join(
            f"  - \"{r['title']}\" (angle: {r.get('angle', 'unknown')}) — {r.get('thesis', '')}"
            for r in rejected_summaries
        )
        rejection_block = f"""\
## REJECTED PATTERNS — ANTI-EXAMPLES

The creator previously rejected ideas like these. Treat them as explicit anti-examples and avoid this pattern entirely:

{reject_lines}"""
        sections.append(rejection_block)

    # 6. Output instructions
    output_block = """\
## OUTPUT INSTRUCTIONS

Generate exactly 3 distinct video ideas. Return ONLY a JSON array — no prose, no code fences, no preamble, no trailing text.

Each element must have these exact fields:
{
  "title": "Colin & Samir-style title, sentence case, ready to use",
  "thumbnail": "4-word hook text + expression + composition description + yellow-gold accent placement",
  "cold_open": "First 5 seconds of the video in the creator's voice, using at least one signature phrase (honestly / pretty much / definitely / just / so yeah)",
  "thesis": "One sentence: what this video really argues",
  "outline": {
    "hook": "opening beat",
    "conflict": "tension or problem introduced",
    "resolution": "payoff or answer",
    "next_hook": "tease that keeps viewers watching"
  },
  "audience_fit": "One sentence on why this lands specifically for working professionals 25-35",
  "tone_mode": "Becca Farsace" or "MKBHD" or "hybrid",
  "complexity": <integer 1-5>,
  "ingredients_used": {
    "angle": "...",
    "format": "...",
    "timeliness": "...",
    "emotional_hook": "...",
    "pillar_blend": "...",
    "wildcards": [...]
  }
}

The 3 ideas must be genuinely distinct from each other — different topics, different angles, different emotional entry points."""
    sections.append(output_block)

    return "\n\n---\n\n".join(sections)
