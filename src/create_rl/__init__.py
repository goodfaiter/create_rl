"""create_rl: simulator-independent modular RL environments.

The module framework (BaseModule, ModuleContainer, ModuleManager and its registry), the observation / reward /
termination managers, the generic modules (action processing, episode restarts, action rewards, episode length), the
config loading and :class:`ModularEnvironment`. Simulator packages (create_rl_vsim, create_rl_goat) add the modules
that build and step their simulation and register a :class:`create_rl.backend.SimBackend`; create_rl_pipeline runs
them with rl_games.
"""
