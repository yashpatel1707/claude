import random
from dataclasses import dataclass

ANGLES = [
    "contrarian take",
    "vulnerability hook",
    "cost/money frame",
    "before/after transformation",
    "insider deal angle",
    "frustrated-rant-turned-framework",
    "testing a viral claim",
    "switching after years",
    "what nobody talks about",
    "I was wrong about X",
    "the real reason X happened",
    "X is not what you think",
]

FORMATS = [
    "single product deep review",
    "A vs B with verdict",
    "ranked list (best 5 X for Y)",
    "essay opinion piece",
    "news reaction with hot take",
    "tutorial wrapped in narrative",
    "7-day experiment",
    "30-day experiment",
    "self-interview",
    "tier list",
    "buyer's guide for working pros",
    "myth-busting explainer",
    "behind-the-scenes process",
]

TIMELINESS = [
    "evergreen",
    "rides current Apple rumor cycle",
    "tied to recent keynote/event",
    "seasonal",
    "react to competitor news",
    "tied to my own life moment",
]

EMOTIONAL_HOOKS = [
    "FOMO",
    "validation",
    "relief",
    "curiosity",
    "vindication",
    "discovery",
    "frustration",
    "delight",
]

PILLAR_BLENDS = [
    "pure desk setup",
    "pure EDC",
    "pure review",
    "desk + review",
    "EDC + review",
    "desk + EDC",
    "all three",
]

WILDCARDS = [
    "personal anecdote (girlfriend/family)",
    "tie to full-time job context",
    "SAMTIME-style comedic beat",
    "Andres Vidoza shooting structure",
    "TagZ-style mid-video explainer",
    "open from inside my Jersey City apartment",
    "deliberately break a YouTube convention",
    "use ONE signature phrase as the title",
]


@dataclass
class SampledIngredients:
    angle: str
    format: str
    timeliness: str
    emotional_hook: str
    pillar_blend: str
    wildcards: list[str]
    seed: int

    def to_dict(self) -> dict:
        return {
            "angle": self.angle,
            "format": self.format,
            "timeliness": self.timeliness,
            "emotional_hook": self.emotional_hook,
            "pillar_blend": self.pillar_blend,
            "wildcards": self.wildcards,
            "seed": self.seed,
        }


def sample(
    seed: int | None = None,
    locked_pillar: str | None = None,
    locked_format: str | None = None,
    chaos: bool = False,
) -> SampledIngredients:
    if seed is None:
        seed = random.randint(0, 2**32 - 1)

    rng = random.Random(seed)

    angle = rng.choice(ANGLES)
    fmt = locked_format if locked_format else rng.choice(FORMATS)
    timeliness = rng.choice(TIMELINESS)
    emotional_hook = rng.choice(EMOTIONAL_HOOKS)
    pillar_blend = locked_pillar if locked_pillar else rng.choice(PILLAR_BLENDS)

    wildcard_count = rng.randint(3, 4) if chaos else rng.randint(1, 2)
    wildcards = rng.sample(WILDCARDS, min(wildcard_count, len(WILDCARDS)))

    if chaos:
        # drop one of the minor constraints by blanking it with a permissive label
        drop_target = rng.choice(["timeliness", "emotional_hook"])
        if drop_target == "timeliness":
            timeliness = "any timeliness — your call"
        else:
            emotional_hook = "any emotion — your call"

    return SampledIngredients(
        angle=angle,
        format=fmt,
        timeliness=timeliness,
        emotional_hook=emotional_hook,
        pillar_blend=pillar_blend,
        wildcards=wildcards,
        seed=seed,
    )
