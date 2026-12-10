"""Penalty for large actions."""

from __future__ import annotations

from typing import Any

import torch

from create_rl.modules.rewards.reward_base_module import RewardBaseModule
from create_rl.modules.rewards.reward_manager_module import register_reward


@torch.jit.script
def _action_penalty_reward_jit(
    actions: torch.Tensor,
    scale: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Negative reward proportional to squared action magnitude.

    Returns scaled reward and raw (unscaled) reward for logging.
    """
    raw = -torch.sum(actions * actions, dim=-1)
    return scale * raw, raw


@register_reward("action_penalty_reward")
class ActionPenaltyReward(RewardBaseModule):
    """Negative reward proportional to the squared action magnitude, ``-scale * sum(a^2)``.

    ``a`` is the policy's raw action (in [-1, 1]), or with ``scaled: true`` the scaled action the env applies
    (``scaled_act_buf``, e.g. the change of the spool angle in rad: a raw 0 is not necessarily no change when the
    action range is asymmetric).

    Config::

        action_penalty_reward:
          scale: 0.01
          scaled: false
    """

    def compute(self, env: Any) -> torch.Tensor:
        scale = float(self.config.get("scale", 0.01))
        actions = env.module_manager.container.scaled_act_buf if self.config.get("scaled", False) else env.act_buf
        reward, raw = _action_penalty_reward_jit(actions, scale)

        env.info["rewards"]["action_penalty"] = raw.sum().item() / env.total_num_envs
        return reward
