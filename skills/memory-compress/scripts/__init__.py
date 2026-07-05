"""Memory compress scripts.

Adapted from JuliusBrussee/caveman (MIT License), plugins/caveman/skills/caveman-compress.
Compresses natural language markdown files into dev-squad:lakonik-style dense prose
to save input tokens on repeated re-reads (e.g. .dev-squad/{memory,gotchas,record}.md
injected at every SubagentStart).
"""

__all__ = ["cli", "compress", "detect", "validate"]

__version__ = "1.0.0"
