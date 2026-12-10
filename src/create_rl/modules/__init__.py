"""Module framework and the simulator-independent modules.

Importing this registers the generic modules (observation / reward / termination managers, process_fixed_actions,
reset_envs) in :data:`DEFAULT_REGISTRY`; simulator packages register theirs when imported.
"""

from create_rl.modules.base_module import BaseModule, curriculum_range, merge_export_info, seconds_to_steps
from create_rl.modules.module_container import ModuleContainer
from create_rl.modules.module_manager import DEFAULT_REGISTRY, ModuleManager, register_module
from create_rl.modules.observations import (
    OBSERVATION_REGISTRY,
    ObservationBaseModule,
    ObservationManagerModule,
    register_observation,
)
from create_rl.modules.process_fixed_actions_module import ProcessFixedActionsModule
from create_rl.modules.reset_envs_module import ResetEnvsModule
from create_rl.modules.rewards import REWARD_REGISTRY, RewardBaseModule, RewardManagerModule, register_reward
from create_rl.modules.terminations import (
    TERMINATION_REGISTRY,
    ProgressModule,
    TerminationBaseModule,
    TerminationManagerModule,
    register_termination,
)

__all__ = [
    "DEFAULT_REGISTRY",
    "OBSERVATION_REGISTRY",
    "REWARD_REGISTRY",
    "TERMINATION_REGISTRY",
    "BaseModule",
    "ModuleContainer",
    "ModuleManager",
    "ObservationBaseModule",
    "ObservationManagerModule",
    "ProcessFixedActionsModule",
    "ProgressModule",
    "ResetEnvsModule",
    "RewardBaseModule",
    "RewardManagerModule",
    "TerminationBaseModule",
    "TerminationManagerModule",
    "curriculum_range",
    "merge_export_info",
    "register_module",
    "register_observation",
    "register_reward",
    "register_termination",
    "seconds_to_steps",
]
