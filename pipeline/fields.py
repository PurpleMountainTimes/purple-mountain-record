"""Field rules for the record.

An award counts toward a field only when its title names that field.
Titles are short and plain, so these rules miss some awards. Every total
built from them is a floor, not a ceiling.

Some words look like a field but are not. Before matching, we remove
phrases such as free-space optics, design space, quantum dots, quantum
cascade lasers and quantum efficiency. We also drop entanglement in
fishing gear and marine titles. METHOD.md lists what each rule removed.
"""

import re

FIELDS = {
    "AI": re.compile(
        r"artificial intelligence|machine learning|deep learning|neural net"
        r"|\bA\.?I\.?\b|computer vision|large language|\bLLMs?\b|\bgenerative"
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
        r"|exoskeleton|manipulator",
        re.I,
    ),
}

# Phrases removed from a title before a field rule runs.
REMOVE = {
    "Space": re.compile(
        r"free[- ]space|design space|space[- ]time|state[- ]space|search space"
        r"|latent space|trade[- ]?space|white space|orbital angular momentum",
        re.I,
    ),
    "Quantum": re.compile(
        r"quantum[- ](dots?|cascade|wells?|efficienc\w*|yield)|disentangl\w*",
        re.I,
    ),
}

# Entanglement in these titles means nets and ropes, not physics.
MARINE = re.compile(r"marine|lobster|ropeless|carpet|whale|fishing", re.I)
QUANTUM_CORE = re.compile(r"quantum|qubit|rydberg|photon", re.I)


def in_field(name, title):
    """True when an award title names the field."""
    text = title or ""
    if name in REMOVE:
        text = REMOVE[name].sub(" ", text)
    if not FIELDS[name].search(text):
        return False
    if name == "Quantum" and MARINE.search(text) and not QUANTUM_CORE.search(text):
        return False
    return True


def fields_for(title):
    """Return the list of fields an award title names, in a fixed order."""
    return [name for name in FIELDS if in_field(name, title)]
