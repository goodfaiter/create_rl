"""Penalty for large actions, weighted per action dimension."""

from __future__ import annotations

from typing import Any

import torch

from create_rl.modules.rewards.reward_base_module import RewardBaseModule
from create_rl.modules.rewards.reward_manager_module import register_reward


@torch.jit.script
def _weighted_action_penalty_reward_jit(
    actions: torch.Tensor,
    weights: torch.Tensor,
    scale: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Negative reward proportional to the weighted squared action magnitude.

    Returns scaled reward and raw (unscaled) reward for logging.
    """
    raw = -torch.sum(weights * actions * actions, dim=-1)
    return scale * raw, raw


@register_reward("weighted_action_penalty_reward")
class WeightedActionPenaltyReward(RewardBaseModule):
    """Negative reward proportional to the weighted squared action magnitude, ``-scale * sum(w_i * a_i^2)``: as
    action_penalty_reward, with one weight per action dimension, e.g. to discourage some actuators (a weight 0 leaves
    that action free).

    ``a`` is the policy's raw action (in [-1, 1]), or with ``scaled: true`` the scaled action the env applies
    (``scaled_act_buf``, e.g. the change of the spool angle in rad).

    Config::

        weighted_action_penalty_reward:
          scale: 0.1
          scaled: true
          weights: [1.0, 1.0, 0.0, 0.0]  # one per action, in the action order
    """

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(config)
        weights = self.config.get("weights")
        if not isinstance(weights, (list, tuple)) or not weights:
            raise RuntimeError(f"weighted_action_penalty_reward needs 'weights': one number per action, got {weights!r}.")
        self._weights_list = [float(w) for w in weights]
        self._weights: torch.Tensor | None = None

    def compute(self, env: Any) -> torch.Tensor:
        scale = float(self.config.get("scale", 0.01))
        actions = env.module_manager.container.scaled_act_buf if self.config.get("scaled", False) else env.act_buf
        if self._weights is None:
            if len(self._weights_list) != actions.shape[-1]:
                raise RuntimeError(f"weighted_action_penalty_reward 'weights' has {len(self._weights_list)} entries, the "
                                   f"env has {actions.shape[-1]} actions.")
            self._weights = torch.tensor(self._weights_list, device=actions.device, dtype=actions.dtype)
        reward, raw = _weighted_action_penalty_reward_jit(actions, self._weights, scale)

        env.info["rewards"]["weighted_action_penalty"] = raw.sum().item() / env.total_num_envs
        return reward
