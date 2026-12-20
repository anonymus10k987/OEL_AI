"""Builds the twist objects named by the instance and config.json."""
from .fog import Fog
from .tidal import TidalFords
from .wind import WindDrift

TRANSITION_TWISTS = {"wind_drift": WindDrift}
THIRD_TWISTS = {"tidal_fords": TidalFords}       # our group's approved third twist
OBSERVATION_TWISTS = {"fog_partial_observability": Fog}


def _params(cfg, name):
    return {k: v for k, v in cfg.get(name, {}).items() if not k.startswith("_")}


def build_twists(inst):
    """Return (transition_twists, fog_or_None) for the instance.

    Transition twists change costs/moves/state and go into the World; fog
    changes what the agent observes and is used by the online executor.
    """
    tcfg = inst.config.get("twists", {})
    trans, fog = [], None
    for name in inst.twists:
        if name in TRANSITION_TWISTS:
            trans.append(TRANSITION_TWISTS[name](**_params(tcfg, name)))
        elif name in OBSERVATION_TWISTS:
            fog = OBSERVATION_TWISTS[name](**_params(tcfg, name))
        else:
            raise NotImplementedError(f"twist {name} is not implemented in this repo")
    third = tcfg.get("third_twist", {}) or {}
    tname = third.get("name")
    if tname:                                  # null switches it off (used for the twist-effect table)
        if tname not in THIRD_TWISTS:
            raise ValueError(f"unknown third twist {tname}; available: {list(THIRD_TWISTS)}")
        trans.append(THIRD_TWISTS[tname](**_params(third, tname)))
    return trans, fog


def twist_factory(inst):
    """Callable returning fresh transition-twist objects (each World binds its own)."""
    return lambda: build_twists(inst)[0]
