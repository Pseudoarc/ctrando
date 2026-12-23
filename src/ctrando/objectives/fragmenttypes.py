"""Module defining types for fragment rewards"""

import enum


class EpochRewards(enum.Enum):
    EPOCH = enum.auto()
    FLIGHT = enum.auto()
    DARK_AGES_TIMEGAUGE = enum.auto()
    ALGETTY_PORTAL = enum.auto()
    APOCALYPSE_TIMEGAUGE = enum.auto()
    JUST_WIN = enum.auto()


class CharBuffRewards(enum.Enum):
    HASTE = enum.auto()
    MASTERS_CROWN = enum.auto()
    GREENDREAM = enum.auto()
    STATUS = enum.auto()
    SHIELD = enum.auto()
    BARRIER = enum.auto()


class CharStatRewards(enum.Enum):
    POWER_BOOST = enum.auto()
    STAMINA_BOOST = enum.auto()
    MAGIC_BOOST = enum.auto()
    HIT_BOOST = enum.auto()
    SPEED_BOOST = enum.auto()
    MDEF_BOOST = enum.auto()
    HP_BOOST = enum.auto()
    MP_BOOST = enum.auto()
