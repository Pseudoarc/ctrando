"""Options which control treasure rewards"""

import argparse
from collections.abc import Iterable
import functools
import enum
import typing

from ctrando.arguments import argumenttypes
from ctrando.arguments import shopoptions
from ctrando.common.ctenums import ItemID, TreasureID as TID


class TreasurePool(enum.StrEnum):
    VANILLA = "vanilla"
    RANDOM = "random"
    TIERED_RANDOM = "tiered_random"


class PoolModifiers(enum.StrEnum):
    EMPTY = "empty"
    TAB = "tab"


class TreasureScheme(enum.StrEnum):
    SHUFFLE = "shuffle"
    LOGIC_DEPTH = "logic_depth"


def verify_pool_specifier(spec: str) -> str:
    spec = "".join(spec.lower().split())
    parse_pool_specifier(spec)
    return spec


def parse_pool_specifier(spec: str) -> dict[float, TreasurePool | PoolModifiers]:
    spec = "".join(spec.lower().split())

    if spec == "none":
        return dict()

    parts = spec.split(",")

    total_weight = 0
    temp_dict: dict[float, TreasurePool | PoolModifiers] = dict()

    for part in parts:
        split = part.split(":")
        if len(split) == 1:
            weight = 1.0
            token = split[0]
        elif len(split) == 2:
            weight, token = split
        else:
            raise ValueError(f"Too many \":\" in {part}")

        if (weight_float := float(weight)) <= 0:
            raise ValueError

        total_weight += weight_float
        enum_item: TreasurePool | PoolModifiers
        if token in TreasurePool:
            enum_item = TreasurePool(token)
        elif token in PoolModifiers:
            enum_item = PoolModifiers(token)
        else:
            raise ValueError(f"Invalid specifier: {token}")

        temp_dict[weight_float] = enum_item

    if total_weight <= 0:
        raise ValueError

    return {
        key/total_weight: val for (key, val) in temp_dict.items()
    }


class LootGroup:
    def __init__(
            self,
            item_pool: Iterable[ItemID],
            spot_pool: Iterable[TID],
            fill_rate: float
    ):
        self.item_pool = item_pool
        self.spot_pool = spot_pool
        self.fill_rate = fill_rate



class TreasureOptions:
    _default_good_loot: typing.ClassVar[tuple[ItemID, ...]] = (
        ItemID.MEGAELIXIR, ItemID.HYPERETHER, ItemID.ELIXIR, ItemID.SPEED_TAB,
        ItemID.RAINBOW, ItemID.SHIVA_EDGE, ItemID.SWALLOW,
        ItemID.VALKERYE, ItemID.SIREN,
        ItemID.WONDERSHOT, ItemID.TABAN_SUIT,
        ItemID.CRISIS_ARM, ItemID.TERRA_ARM,
        ItemID.MASAMUNE_2,
        ItemID.BRONZEFIST,
        ItemID.DOOMSICKLE, ItemID.GLOOM_HELM, ItemID.GLOOM_CAPE,
        ItemID.PRISMSPECS, ItemID.PRISMDRESS, ItemID.PRISM_HELM,
        ItemID.SUN_SHADES, ItemID.VIGIL_HAT, ItemID.SAFE_HELM,
        ItemID.HASTE_HELM, ItemID.FLEA_VEST, ItemID.RBOW_HELM,
        ItemID.MERMAIDCAP, ItemID.DARK_HELM,
        ItemID.NOVA_ARMOR, ItemID.MOON_ARMOR, ItemID.ZODIACCAPE,
        ItemID.GOLD_STUD,
        ItemID.GOLD_ERNG,
        ItemID.BLUE_ROCK, ItemID.GOLD_ROCK, ItemID.BLACK_ROCK,
        ItemID.WHITE_ROCK, ItemID.SILVERROCK,
        ItemID.DRAGON_TEAR, ItemID.VALOR_CREST,
    )
    _default_good_loot_spots: typing.ClassVar[tuple[TID, ...]] = (
        TID.EOT_GASPAR_REWARD, TID.BEKKLER_KEY,
        TID.FAIR_PENDANT, TID.ZEAL_MAMMON_MACHINE, TID.MT_WOE_KEY,
        TID.GIANTS_CLAW_KEY, TID.KINGS_TRIAL_KEY, TID.YAKRAS_ROOM,
        TID.SNAIL_STOP_KEY, TID.DENADORO_MTS_KEY, TID.FROGS_BURROW_LEFT,
        TID.MELCHIOR_FORGE_MASA, TID.CYRUS_GRAVE_KEY, TID.TATA_REWARD,
        TID.FIONA_KEY, TID.SUN_KEEP_2300, TID.JERKY_GIFT, TID.ARRIS_DOME_DOAN_KEY,
        TID.ARRIS_DOME_FOOD_LOCKER_KEY, TID.REPTITE_LAIR_KEY, TID.TABAN_GIFT_VEST,
        TID.GENO_DOME_BOSS_1, TID.SUN_PALACE_KEY, TID.PRISON_TOWER_1000,
        TID.OZZIES_FORT_FINAL_2, TID.ZENAN_BRIDGE_CHEF, TID.ZENAN_BRIDGE_CAPTAIN,
        TID.LAZY_CARPENTER, TID.PYRAMID_LEFT, TID.MELCHIOR_SUNSTONE_SPECS,
        TID.MELCHIOR_SUNSTONE_RAINBOW,
        TID.MELCHIOR_RAINBOW_SHELL, TID.FACTORY_RUINS_GENERATOR,
        TID.DEATH_PEAK_SOUTH_FACE_SUMMIT,
        TID.LUCCA_WONDERSHOT, TID.HUNTING_RANGE_NU_REWARD, TID.ENHASA_NU_BATTLE_MAGIC_TAB,
        TID.SEWERS_3, TID.LAB_32_RACE_LOG, TID.DORINO_BROMIDE_MAGIC_TAB,
        TID.FACTORY_RIGHT_INFO_ARCHIVE,

        TID.HECKRAN_CAVE_SIDETRACK,
        TID.TABAN_SUNSHADES,
        TID.GENO_DOME_BOSS_2, TID.PYRAMID_RIGHT, TID.OZZIES_FORT_FINAL_1,
        TID.BLACK_OMEN_TERRA_ROCK, TID.GIANTS_CLAW_ROCK,
        TID.DENADORO_ROCK, TID.DENADORO_MTS_WATERFALL_TOP_1,
        TID.KAJAR_ROCK, TID.LARUBA_ROCK,
        TID.BLACK_OMEN_NU_HALL_W, TID.BLACK_OMEN_NU_HALL_E, TID.BLACK_OMEN_NU_HALL_NE,
        TID.BLACK_OMEN_NU_HALL_SE, TID.BLACK_OMEN_NU_HALL_SW, TID.BLACK_OMEN_NU_HALL_NW,
        TID.ARRIS_DOME_SEAL_1, TID.ARRIS_DOME_SEAL_2, TID.ARRIS_DOME_SEAL_3,
        TID.ARRIS_DOME_SEAL_4, TID.BANGOR_DOME_SEAL_1, TID.BANGOR_DOME_SEAL_2,
        TID.BANGOR_DOME_SEAL_3, TID.TRANN_DOME_SEAL_1, TID.TRANN_DOME_SEAL_2,
        TID.OZZIES_FORT_GUILLOTINES_2, TID.OZZIES_FORT_GUILLOTINES_3, TID.OZZIES_FORT_GUILLOTINES_4,
        TID.BLACKBIRD_DUCTS_MAGIC_TAB,
        TID.OCEAN_PALACE_SWITCH_SECRET,
        TID.CRONOS_MOM,
    )
    _default_good_loot_rate = 0.75
    _default_post_assign_shuffle_rate = 0.5
    _default_treasure_pool = TreasurePool.VANILLA
    _default_treasure_scheme = TreasureScheme.SHUFFLE
    _default_trading_post_base_cost = 3
    _default_trading_post_upgrade_cost = 3
    _default_trading_post_special_cost = 10
    _default_custom_loot_pool = "none"
    _default_johnny_key_threshold = 1500

    _default_johnny_low_threshold = 1200
    _default_johnny_low_item = ItemID.MID_TONIC
    _default_johnny_low_quantity = 5

    _default_johnny_mid_threshold = 2000
    _default_johnny_mid_item = ItemID.ETHER
    _default_johnny_mid_quantity = 5

    _default_johnny_high_threshold = 2300
    _default_johnny_high_item = ItemID.FULL_ETHER
    _default_johnny_high_quantity = 5

    _default_tech_level_treasures = False
    _default_extra_tech_levels_per_char = 0
    _default_tech_level_spots: typing.ClassVar[tuple[TID, ...]] = tuple()
    tech_level_excluded_spots: typing.ClassVar[tuple[TID, ...]] = (
        TID.TRADING_POST_PETAL_FANG_BASE, TID.TRADING_POST_PETAL_FANG_UPGRADE,
        TID.TRADING_POST_PETAL_HORN_BASE, TID.TRADING_POST_PETAL_HORN_UPGRADE,
        TID.TRADING_POST_PETAL_FEATHER_BASE, TID.TRADING_POST_PETAL_FEATHER_UPGRADE,
        TID.TRADING_POST_FANG_HORN_BASE, TID.TRADING_POST_FANG_HORN_UPGRADE,
        TID.TRADING_POST_FANG_FEATHER_BASE, TID.TRADING_POST_FANG_FEATHER_UPGRADE,
        TID.TRADING_POST_HORN_FEATHER_BASE, TID.TRADING_POST_HORN_FEATHER_UPGRADE,
        TID.TRADING_POST_SPECIAL
    )
    _default_guaranteed_loot: typing.ClassVar[tuple[TID,...]] = tuple()
    _default_guaranteed_loot_exact: typing.ClassVar[tuple[TID, ...]] = tuple()
    _default_num_fragments_in_pool: typing.ClassVar[int] = 0
    def __init__(
            self,
            loot_assignment_scheme: TreasureScheme = _default_treasure_scheme,
            good_loot_spots: Iterable[TID] = _default_good_loot_spots,
            good_loot: Iterable[ItemID] = _default_good_loot,
            good_loot_rate: float = _default_good_loot_rate,
            loot_pool = _default_treasure_pool,
            post_assign_shuffle_rate = _default_post_assign_shuffle_rate,
            trading_post_base_cost = _default_trading_post_base_cost,
            trading_post_upgrade_cost = _default_trading_post_upgrade_cost,
            trading_post_special_cost=_default_trading_post_special_cost,
            custom_loot_pool=_default_custom_loot_pool,
            johnny_key_threshold=_default_johnny_key_threshold,
            johnny_low_threshold=_default_johnny_low_threshold,
            johnny_low_item=_default_johnny_low_item,
            johnny_low_quantity=_default_johnny_low_quantity,
            johnny_mid_threshold=_default_johnny_mid_threshold,
            johnny_mid_item=_default_johnny_mid_item,
            johnny_mid_quantity=_default_johnny_mid_quantity,
            johnny_high_threshold=_default_johnny_high_threshold,
            johnny_high_item=_default_johnny_high_item,
            johnny_high_quantity=_default_johnny_high_quantity,
            use_tech_level_treasures=_default_tech_level_treasures,
            extra_tech_levels_per_char=_default_extra_tech_levels_per_char,
            tech_level_forced_spots =_default_tech_level_spots,
            guaranteed_loot = _default_guaranteed_loot,
            guaranteed_loot_exact = _default_guaranteed_loot_exact,
            split_linked_chests: bool = False,
            num_fragments_in_pool: int = _default_num_fragments_in_pool,
            **kwargs
    ):
        self.loot_pool = loot_pool
        self.loot_assignment_scheme = loot_assignment_scheme
        self.post_assign_shuffle_rate = post_assign_shuffle_rate
        self.trading_post_base_cost = trading_post_base_cost
        self.trading_post_upgrade_cost = trading_post_upgrade_cost
        self.trading_post_special_cost = trading_post_special_cost
        self.custom_loot_pool = custom_loot_pool
        self.johnny_key_threshold = johnny_key_threshold

        self.johnny_low_threshold = johnny_low_threshold
        self.johnny_low_item = johnny_low_item
        self.johnny_low_quantity = johnny_low_quantity

        self.johnny_mid_threshold = johnny_mid_threshold
        self.johnny_mid_item = johnny_mid_item
        self.johnny_mid_quantity = johnny_mid_quantity

        self.johnny_high_threshold = johnny_high_threshold
        self.johnny_high_item = johnny_high_item
        self.johnny_high_quantity = johnny_high_quantity

        self.use_tech_level_treasures = use_tech_level_treasures
        self.extra_tech_levels_per_char = extra_tech_levels_per_char
        self.tech_level_forced_spots = tech_level_forced_spots

        self.guaranteed_loot = guaranteed_loot
        self.guaranteed_loot_exact = guaranteed_loot_exact
        self.split_linked_chests = split_linked_chests

        self.num_fragments_in_pool = num_fragments_in_pool

        if not (johnny_low_threshold <= johnny_mid_threshold <= johnny_high_threshold):
            raise ValueError("Johnny thresholds must be in order.")

        self.loot_groups = [LootGroup(good_loot, list(set(good_loot_spots)), good_loot_rate)]

        loot_group_ind = 2
        while True:
            suffix = f"_{loot_group_ind}"
            loot_pool = kwargs.get(f"good_loot{suffix}", tuple())
            spot_pool = kwargs.get(f"good_loot_spots{suffix}", tuple())
            rate = kwargs.get(f"good_loot_rate{suffix}", 0)

            if any(not x for x in (loot_pool, spot_pool, rate)):
                break

            self.loot_groups.append(LootGroup(loot_pool, list(set(spot_pool)), rate))
            loot_group_ind += 1


    @classmethod
    def get_argument_spec(cls) -> argumenttypes.ArgSpec:
        spec = {
            "loot_pool": argumenttypes.arg_from_enum(
                TreasurePool, cls._default_treasure_pool,
                "Method to determine which loot is available for assignment"
            ),
            "custom_loot_pool": argumenttypes.StringArgument(
                "Custom distribution for loot pool (e.g. 75:\"vanilla\", 25:\"random\")."
                " Overrides loot_pool.  Leave \"none\" to ignore.",
                parser=verify_pool_specifier,
                default_value=cls._default_custom_loot_pool
            ),
            "loot_assignment_scheme": argumenttypes.arg_from_enum(
                TreasureScheme, cls._default_treasure_scheme,
                "Method used to assign loot."
            ),
            "good_loot": argumenttypes.arg_multiple_from_enum(
                ItemID, cls._default_good_loot,
                "Loot that is considered to be good (ignored by vanilla)",
                available_pool=[
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ]
            ),
            "good_loot_spots": argumenttypes.arg_multiple_from_enum(
                TID, cls._default_good_loot_spots,
                "Spots which will be given a random good reward (ignored by vanilla)"
            ),
            "good_loot_rate": argumenttypes.DiscreteNumericalArg(
                0.0, 1.0, 0.05, cls._default_good_loot_rate,
                "Percent chance to fill a good loot spot with good loot",
                type_fn=float
            ),
            "post_assign_shuffle_rate": argumenttypes.DiscreteNumericalArg(
              0.0, 1.0, 0.1, cls._default_post_assign_shuffle_rate,
                "Percent chance to shuffle after basic assignment", type_fn=float
            ),
            "trading_post_base_cost": argumenttypes.DiscreteNumericalArg(
                1, 10, 1, cls._default_trading_post_base_cost,
                "Number of materials of each type required for base trade",
                type_fn=int
            ),
            "trading_post_upgrade_cost": argumenttypes.DiscreteNumericalArg(
                1, 10, 1, cls._default_trading_post_upgrade_cost,
                "Number of materials of each type required for upgraded trade",
                type_fn=int
            ),
            "trading_post_special_cost": argumenttypes.DiscreteNumericalArg(
                1, 15, 1, cls._default_trading_post_special_cost,
                "Number of materials of each type required for special trade",
                type_fn=int
            ),
            "johnny_key_threshold": argumenttypes.DiscreteNumericalArg(
                0, 2500, 100, cls._default_johnny_key_threshold,
                "Points needed for the Johnny key item",
                type_fn=int
            ),
            "johnny_low_threshold": argumenttypes.DiscreteNumericalArg(
                0, 2500, 100, cls._default_johnny_low_threshold,
                "Points needed for the low tier Johnny rewards",
                type_fn=int
            ),
            "johnny_low_item": argumenttypes.DiscreteCategorialArg(
                [
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ], cls._default_johnny_low_item,
                "Low tier Johnny item reward",
                choice_from_str_fn=argumenttypes.str_to_enum_fn_maker(enum_type=ItemID),
                str_from_choice_fn=functools.partial(argumenttypes.enum_to_str, enum_type=ItemID)
            ),
            "johnny_low_quantity": argumenttypes.DiscreteNumericalArg(
                1, 10, 1, cls._default_johnny_low_quantity,
                "Number of items for the low tier Johnny reward",
                type_fn=int
            ),
            "johnny_mid_threshold": argumenttypes.DiscreteNumericalArg(
                0, 2500, 100, cls._default_johnny_mid_threshold,
                "Points needed for the mid tier Johnny rewards",
                type_fn=int
            ),
            "johnny_mid_item": argumenttypes.DiscreteCategorialArg(
                [
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ], cls._default_johnny_mid_item,
                "Mid tier Johnny item reward",
                choice_from_str_fn=argumenttypes.str_to_enum_fn_maker(enum_type=ItemID),
                str_from_choice_fn=functools.partial(argumenttypes.enum_to_str, enum_type=ItemID)
            ),
            "johnny_mid_quantity": argumenttypes.DiscreteNumericalArg(
                1, 10, 1, cls._default_johnny_mid_quantity,
                "Number of items for the mid tier Johnny reward",
                type_fn=int
            ),
            "johnny_high_threshold": argumenttypes.DiscreteNumericalArg(
                0, 2500, 100, cls._default_johnny_high_threshold,
                "Points needed for the high tier Johnny rewards",
                type_fn=int
            ),
            "johnny_high_item": argumenttypes.DiscreteCategorialArg(
                [
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ], cls._default_johnny_high_item,
                "High tier Johnny item reward",
                choice_from_str_fn=argumenttypes.str_to_enum_fn_maker(enum_type=ItemID),
                str_from_choice_fn=functools.partial(argumenttypes.enum_to_str, enum_type=ItemID)
            ),
            "johnny_high_quantity": argumenttypes.DiscreteNumericalArg(
                1, 10, 1, cls._default_johnny_high_quantity,
                "Number of items for the high tier Johnny reward",
                type_fn=int
            ),
            "use_tech_level_treasures": argumenttypes.FlagArg(
                "Allow character tech levels to appear in treasure spots"
            ),
            "extra_tech_levels_per_char": argumenttypes.DiscreteNumericalArg(
                0, 5, 1, cls._default_extra_tech_levels_per_char,
                "Number of extra Tech Level increases to include for each character",
                type_fn=int
            ),
            "tech_level_forced_spots": argumenttypes.arg_multiple_from_enum(
                TID, cls._default_tech_level_spots,
                "Spots guaranteed to have a tech level (unless KI assignment)",
                available_pool=[
                    x for x in TID if x not in cls.tech_level_excluded_spots
                ],
                allow_duplicates=False
            ),
            "guaranteed_loot": argumenttypes.arg_multiple_from_enum(
                ItemID, cls._default_guaranteed_loot,
                "Items guaranteed to appear in the loot pool",
                available_pool=[
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ],
                allow_duplicates=False
            ),
            "guaranteed_loot_exact": argumenttypes.arg_multiple_from_enum(
                ItemID, cls._default_guaranteed_loot,
                "Items guaranteed to appear in the loot pool (including count)",
                available_pool=[
                    x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                ],
                allow_duplicates=True
            ),
            "split_linked_chests": argumenttypes.FlagArg(
                "Remove dependency between versions of charged chests and the other NR chests",
            ),
            "num_fragments_in_pool": argumenttypes.DiscreteNumericalArg(
                0, 30, 1, 0,
                "Number of fragments to include in the treasure pool", int
            )
        }

        for ind in range(1, 8):
            suffix = f"_{ind+1}"
            group_dict = {
                "good_loot"+suffix: argumenttypes.arg_multiple_from_enum(
                    ItemID, tuple(),
                    f"Loot that is considered to be good for pool {ind+1} (ignored by vanilla)",
                    available_pool=[
                        x for x in ItemID if x not in shopoptions.ShopOptions.unused_items
                    ]
                ),
                "good_loot_spots"+suffix: argumenttypes.arg_multiple_from_enum(
                    TID, tuple(),
                    f"Spots for pool {ind+1} which will be given a random good reward (ignored by vanilla)"
                ),
                "good_loot_rate"+suffix: argumenttypes.DiscreteNumericalArg(
                    0.0, 1.0, 0.05, cls._default_good_loot_rate,
                    f"Percent chance to fill a good loot spot with good loot for pool {ind+1}",
                    type_fn=float
                ),
            }
            spec.update(group_dict)

        return spec



    @classmethod
    def add_group_to_parser(cls, parser: argparse.ArgumentParser):
        """Add these options to the parser."""
        group = parser.add_argument_group(
            "Treasure Options",
            "Options for how non-logical treasures are distributed"
        )

        group.add_argument(
            "--post-assign-shuffle-rate",
            type=lambda val: float(sorted([0, float(val), 1.0])[1]),
            help="Percent chance to shuffle after basic assignment",
            default=argparse.SUPPRESS
        )

        argumenttypes.add_str_enum_to_group(
            group, "--loot-pool", TreasurePool,
            help_str="Method to determine which loot is available for assignment",
        )

        argumenttypes.add_str_enum_to_group(
            group, "--loot-assignment-scheme", TreasureScheme,
            help_str="Method used to assign loot",
        )

        spec = cls.get_argument_spec()
        attr_names = ("trading_post_base_cost", "trading_post_upgrade_cost",
                      "trading_post_special_cost", "custom_loot_pool",
                      "johnny_key_threshold",
                      "johnny_low_threshold", "johnny_low_item", "johnny_low_quantity",
                      "johnny_mid_threshold", "johnny_mid_item", "johnny_mid_quantity",
                      "johnny_high_threshold", "johnny_high_item", "johnny_high_quantity",
                      "use_tech_level_treasures", "extra_tech_levels_per_char",
                      "tech_level_forced_spots",
                      "guaranteed_loot", "guaranteed_loot_exact", "split_linked_chests",
                      "num_fragments_in_pool")
        for attr_name in attr_names:
            arg = spec[attr_name]
            arg_name = argumenttypes.attr_name_to_arg_name(attr_name)
            arg.add_to_argparse(arg_name, group)

        num_loot_groups = 8
        loot_group_arg_names = ("good_loot", "good_loot_spots", "good_loot_rate")
        for ind in range(num_loot_groups):
            suffix = "" if ind == 0 else f"_{ind+1}"
            for name in loot_group_arg_names:
                attr_name = name+suffix
                arg = spec[attr_name]
                arg.add_to_argparse(
                    argumenttypes.attr_name_to_arg_name(attr_name), group
                )


    @classmethod
    def extract_from_namespace(cls, namespace: argparse.Namespace):
        attr_names = list(cls.get_argument_spec().keys())

        init_dict = {
            key: getattr(namespace, key)
            for key in attr_names if hasattr(namespace, key)
        }

        return TreasureOptions(**init_dict)
