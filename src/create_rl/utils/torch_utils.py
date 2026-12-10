"""Small torch helpers shared by the modules."""

import torch


@torch.jit.script
def scale(x: torch.Tensor, lower: torch.Tensor, upper: torch.Tensor) -> torch.Tensor:
    """Map ``x`` in [-1, 1] linearly to [lower, upper]."""
    return 0.5 * (x + 1.0) * (upper - lower) + lower
