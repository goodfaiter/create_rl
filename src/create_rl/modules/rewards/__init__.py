"""Reward manager, the base of its sub-modules and the generic (action) rewards."""

from create_rl.modules.rewards.action_oscillation_reward import ActionOscillationReward
from create_rl.modules.rewards.action_penalty_reward import ActionPenaltyReward
from create_rl.modules.rewards.action_smoothness_reward import ActionSmoothnessReward
from create_rl.modules.rewards.reward_base_module import RewardBaseModule
from create_rl.modules.rewards.reward_manager_module import REWARD_REGISTRY, RewardManagerModule, register_reward
from create_rl.modules.rewards.weighted_action_penalty_reward import WeightedActionPenaltyReward

__all__ = [
    "REWARD_REGISTRY",
    "ActionOscillationReward",
    "ActionPenaltyReward",
    "ActionSmoothnessReward",
    "RewardBaseModule",
    "RewardManagerModule",
    "WeightedActionPenaltyReward",
    "register_reward",
]
