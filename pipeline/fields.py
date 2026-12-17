"""Field rules for the record.

An award counts toward a field only when its title names that field.
Titles are short and plain, so these rules miss some awards. Every total
built from them is a floor, not a ceiling.
"""

import re

FIELDS = {
    "AI": re.compile(
        r"artificial intelligence|machine learning|deep learning|neural net"
        r"|\bA\.?I\.?\b|computer vision|large language|\bLLMs?\b|generative"
        r"|reinforcement learning",
        re.I,
    ),
    "Space": re.compile(
        r"\bspace\b|spacecraft|satellite|orbit|cubesat|smallsat|lunar|cislunar"
        r"|planetary|launch vehicle|rocket|in-space|on-orbit|astronaut|spaceborne",
        re.I,
    ),
    "Quantum": re.compile(
        r"quantum|qubit|entangl|rydberg|trapped[- ]ion|atom interferom"
        r"|optical (atomic )?clock|single[- ]photon",
        re.I,
    ),
    "Robotics": re.compile(
        r"robot|autonomous|autonomy|unmanned|drone|\bUA[SV]s?\b|\bU[GU]Vs?\b"
        r"|exoskeleton|manipulat",
        re.I,
    ),
}


def fields_for(title):
    """Return the list of fields an award title names, in a fixed order."""
    title = title or ""
    return [name for name, rule in FIELDS.items() if rule.search(title)]
