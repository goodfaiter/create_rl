"""Simulator backends: how create_rl_pipeline builds and configures a task's environment.

A simulator package (create_rl_vsim, create_rl_goat) registers one :class:`SimBackend` under the entry point group
``create_rl.backends`` in its pyproject.toml::

    [project.entry-points."create_rl.backends"]
    vsim = "create_rl_vsim.backend:BACKEND"

The backend module must stay light (no simulator import at module level): the pipeline loads every backend to find
the one of a task, and imports only that one's environment (:meth:`SimBackend.env_class`). A task belongs to the
backend whose simulator module (``sim_key``, e.g. ``create_rigid_vsim_envs``) its env.yaml configures.
"""

from __future__ import annotations

import argparse
import copy
import importlib
from importlib.metadata import entry_points
from pathlib import Path
from typing import Any

ENTRY_POINT_GROUP = "create_rl.backends"


class SimBackend:
    """One simulator. Subclasses set the class attributes and override the hooks they need.

    The simulator module's config block (``env_config[sim_key]``) takes the keys the pipeline sets: ``num_envs``,
    ``device``, ``seed``, ``rendering``, and gives the control step as ``timestep`` x ``frame_skip``.
    """

    name: str = ""
    sim_key: str = ""  # the env.yaml block of the module that builds the simulation
    task_root: Path | None = None  # the package's task folders (<task>/{env,ppo}.yaml)
    env_class_path: str = "create_rl.envs.modular_environment:ModularEnvironment"

    def env_class(self) -> type:
        """The environment class (imports the simulator and registers its modules)."""
        module, _, name = self.env_class_path.partition(":")
        return getattr(importlib.import_module(module), name)

    def make_env(self, config: dict[str, Any]):
        return self.env_class()(config)

    def sim_config(self, env_config: dict[str, Any]) -> dict[str, Any]:
        """The simulator module's block of ``env_config`` (created if missing)."""
        return env_config.setdefault(self.sim_key, {})

    def control_dt(self, env_config: dict[str, Any]) -> float:
        """The control step (s) of an env config: the simulator's timestep x frame_skip."""
        sim = env_config.get(self.sim_key, {}) or {}
        return float(sim.get("timestep", 1.0 / 60.0)) * int(sim.get("frame_skip", 1))

    def control_keys(self) -> tuple[str, ...]:
        """The simulator keys that set the control step (a distill student must match its teacher in them)."""
        return ("timestep", "frame_skip")

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Simulator-specific command-line options of ``crl`` (e.g. vsim's ``--vsim-path``)."""

    def apply_env_overrides(self, env_config: dict[str, Any], args: argparse.Namespace, rendering: bool) -> None:
        """Apply the simulator-specific command-line options and the rendering choice to ``env_config`` (in place)."""
        self.sim_config(env_config)["rendering"] = rendering

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, sim_key={self.sim_key!r})"


def available_backends() -> dict[str, SimBackend]:
    """Every installed backend by name (the ``create_rl.backends`` entry points)."""
    backends = {}
    for entry in entry_points(group=ENTRY_POINT_GROUP):
        backend = entry.load()
        backends[backend.name or entry.name] = backend
    return backends


def backend_for_config(env_config: dict[str, Any], backends: dict[str, SimBackend] | None = None) -> SimBackend:
    """The backend whose simulator module ``env_config`` configures (its ``sim_key`` block)."""
    backends = available_backends() if backends is None else backends
    found = [b for b in backends.values() if b.sim_key in env_config]
    if len(found) != 1:
        keys = {name: b.sim_key for name, b in backends.items()}
        what = "none" if not found else ", ".join(b.name for b in found)
        raise ValueError(f"The env config must configure exactly one simulator (one of {keys}); it configures {what}.")
    return found[0]


def find_task(task: str, task_root: Path | None = None, backends: dict[str, SimBackend] | None = None) -> Path:
    """The task folder ``<task_root>/<task>``; without ``task_root``, the one of the backend package that has it."""
    if task_root is not None:
        folder = Path(task_root) / task
        if not folder.is_dir():
            raise FileNotFoundError(f"Task folder not found: {folder}")
        return folder
    backends = available_backends() if backends is None else backends
    found = [Path(b.task_root) / task for b in backends.values() if b.task_root and (Path(b.task_root) / task).is_dir()]
    if not found:
        roots = {name: str(b.task_root) for name, b in backends.items()}
        raise FileNotFoundError(f"No task '{task}' in the backends' task folders {roots}; pass --task-root.")
    if len(found) > 1:
        raise ValueError(f"Task '{task}' exists in several backends ({', '.join(map(str, found))}); pass --task-root.")
    return found[0]


def with_sim(env_config: dict[str, Any], backend: SimBackend, **values: Any) -> dict[str, Any]:
    """A copy of ``env_config`` with ``values`` set in its simulator block."""
    env_config = copy.deepcopy(env_config)
    backend.sim_config(env_config).update(values)
    return env_config
