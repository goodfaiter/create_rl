# create_rl

The simulator-independent part of the modular RL environments: the module framework (`BaseModule`, `ModuleContainer`,
`ModuleManager` and its registry), the observation / reward / termination managers, the generic modules
(`process_fixed_actions`, `reset_envs`, `progress`, the action rewards), the config loading (OmegaConf with `${eval:...}`)
and `ModularEnvironment`, which steps the physics through `container.physics_step`.

A simulator package (`create_rl_vsim`, `create_rl_goat`) adds the module that builds its simulation (and sets
`physics_step`, `device`, `total_num_envs`, `control_dt`, the action space) plus its own modules, and registers a
`SimBackend` (`create_rl/backend.py`) under the `create_rl.backends` entry point; `create_rl_pipeline` (`crl`) runs them.
