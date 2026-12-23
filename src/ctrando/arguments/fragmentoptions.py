"""Options for Specifying Fragments/Fragment Rewards"""
import argparse

from ctrando.arguments import argumenttypes
from ctrando.objectives import fragmenttypes

class FragmentOptions:
    _default_keepers_cost_dict: dict[fragmenttypes.EpochRewards, int] = {
        fragmenttypes.EpochRewards.EPOCH: 2,
        fragmenttypes.EpochRewards.FLIGHT: 2,
        fragmenttypes.EpochRewards.DARK_AGES_TIMEGAUGE: 1,
        fragmenttypes.EpochRewards.ALGETTY_PORTAL: 2,
        fragmenttypes.EpochRewards.APOCALYPSE_TIMEGAUGE: 5,
        fragmenttypes.EpochRewards.JUST_WIN: 20
    }

    _default_schala_cost_dict: dict[fragmenttypes.CharBuffRewards, int] = {
        fragmenttypes.CharBuffRewards.HASTE: 2,
        fragmenttypes.CharBuffRewards.MASTERS_CROWN: 2,
        fragmenttypes.CharBuffRewards.GREENDREAM : 2,
        fragmenttypes.CharBuffRewards.STATUS: 2,
        fragmenttypes.CharBuffRewards.SHIELD: 1,
        fragmenttypes.CharBuffRewards.BARRIER: 1,
    }
    _default_boost_cost_dict: dict[fragmenttypes.CharStatRewards, int] = {
        fragmenttypes.CharStatRewards.POWER_BOOST: 1,
        fragmenttypes.CharStatRewards.MAGIC_BOOST: 1,
        fragmenttypes.CharStatRewards.HIT_BOOST: 1,
        fragmenttypes.CharStatRewards.STAMINA_BOOST: 1,
        fragmenttypes.CharStatRewards.MDEF_BOOST: 1,
        fragmenttypes.CharStatRewards.HP_BOOST: 1,
        fragmenttypes.CharStatRewards.MP_BOOST: 1,
        fragmenttypes.CharStatRewards.SPEED_BOOST: 1,
    }
    _default_boost_amount_dict: dict[fragmenttypes.CharStatRewards, int] = {
        fragmenttypes.CharStatRewards.POWER_BOOST: 5,
        fragmenttypes.CharStatRewards.MAGIC_BOOST: 5,
        fragmenttypes.CharStatRewards.HIT_BOOST: 3,
        fragmenttypes.CharStatRewards.STAMINA_BOOST: 5,
        fragmenttypes.CharStatRewards.MDEF_BOOST: 2,
        fragmenttypes.CharStatRewards.HP_BOOST: 20,
        fragmenttypes.CharStatRewards.MP_BOOST: 5,
        fragmenttypes.CharStatRewards.SPEED_BOOST: 1,
    }
    _stat_max_dict: dict[fragmenttypes.CharStatRewards, int] = {
            fragmenttypes.CharStatRewards.POWER_BOOST: 10,
            fragmenttypes.CharStatRewards.MAGIC_BOOST: 10,
            fragmenttypes.CharStatRewards.HIT_BOOST: 10,
            fragmenttypes.CharStatRewards.STAMINA_BOOST: 10,
            fragmenttypes.CharStatRewards.MDEF_BOOST: 10,
            fragmenttypes.CharStatRewards.HP_BOOST: 100,
            fragmenttypes.CharStatRewards.MP_BOOST: 10,
            fragmenttypes.CharStatRewards.SPEED_BOOST: 10,
    }

    def __init__(
            self,
            use_fragment_shops: bool = False,
            keepers_reward_cost_dict: dict[fragmenttypes.EpochRewards, int] | None = None,
            buff_cost_dict: dict[fragmenttypes.CharBuffRewards, int] | None = None,
            boost_cost_dict: dict[fragmenttypes.CharStatRewards, int] | None = None,
            boost_mag_dict: dict[fragmenttypes.CharStatRewards, int] | None = None,
    ):
        if keepers_reward_cost_dict is None:
            keepers_reward_cost_dict = dict(self._default_keepers_cost_dict)

        if buff_cost_dict is None:
            buff_cost_dict = dict(self._default_schala_cost_dict)

        if boost_cost_dict is None:
            boost_cost_dict = dict(self._default_boost_cost_dict)

        if boost_mag_dict is None:
            boost_mag_dict = dict(self._default_boost_amount_dict)

        self.use_fragment_shops = use_fragment_shops

        self.keepers_reward_cost_dict = dict(keepers_reward_cost_dict)
        self.buff_cost_dict = dict(buff_cost_dict)
        self.boost_cost_dict = dict(boost_cost_dict)
        self.boost_mag_dict = dict(boost_mag_dict)

    @classmethod
    def get_argument_spec(cls) -> argumenttypes.ArgSpec:
        spec: argumenttypes.ArgSpec = dict()

        spec["use_fragment_shops"] = argumenttypes.FlagArg(
            "Enable fragment shops at Keeper's Dome, Schala's Room, and poyozo dolls"
        )

        for reward in fragmenttypes.EpochRewards:
            attr_name = f"fragment_{reward.name.lower()}_cost"
            default_value = cls._default_keepers_cost_dict[reward]

            help_name = reward.name.lower().capitalize().replace("_", " ")
            spec[attr_name] = argumenttypes.DiscreteNumericalArg(
                0, 10, 1, default_value,
                f"Cost of {help_name} at Keeper's Dome fragment shop", int
            )

        for reward in fragmenttypes.CharBuffRewards:
            attr_name = f"fragment_{reward.name.lower()}_cost"
            default_value = cls._default_schala_cost_dict[reward]

            help_name = reward.name.lower().capitalize().replace("_", " ")
            spec[attr_name] = argumenttypes.DiscreteNumericalArg(
                0, 10, 1, default_value,
                f"Cost of {help_name} at Schala's fragment shop", int
            )

        for reward in fragmenttypes.CharStatRewards:
            reward_name =  reward.name.lower()
            attr_name = f"fragment_{reward_name}_cost"
            default_value = cls._default_boost_cost_dict[reward]

            help_name = reward.name.lower().capitalize().replace("_", " ")
            spec[attr_name] = argumenttypes.DiscreteNumericalArg(
                0, 10, 1, default_value,
                f"Cost of {help_name} at a poyozo doll fragment shop", int
            )

            attr_name = f"fragment_{reward_name}_amount"
            default_value = cls._default_boost_amount_dict[reward]
            max_value = cls._stat_max_dict[reward]
            if reward == fragmenttypes.CharStatRewards.HP_BOOST:
                interval = 5
            else:
                interval = 1

            spec[attr_name] = argumenttypes.DiscreteNumericalArg(
                0, max_value, interval, default_value,
                "Magnitude of the {help_name} in the poyozo doll fragment shop",
                int
            )

        return spec

    @classmethod
    def add_group_to_parser(cls, parser: argparse.ArgumentParser):
        group = parser.add_argument_group(
            "Fragment Options",
            "Options which control the various fragment ships"
        )
        spec = cls.get_argument_spec()
        for attr_name, arg in spec.items():
            arg_name = argumenttypes.attr_name_to_arg_name(attr_name)
            arg.add_to_argparse(arg_name, group)

    @classmethod
    def extract_from_namespace(cls, namespace: argparse.Namespace):
        keepers_reward_cost_dict: dict[fragmenttypes.EpochRewards, int] = dict()
        buff_cost_dict: dict[fragmenttypes.CharBuffRewards, int] = dict()
        boost_cost_dict: dict[fragmenttypes.CharStatRewards, int] = dict()
        boost_mag_dict: dict[fragmenttypes.CharStatRewards, int] = dict()

        use_shops = getattr(namespace, "use_fragment_shops", False)

        for reward in fragmenttypes.EpochRewards:
            attr_name = f"fragment_{reward.name.lower()}_cost"
            default_value = cls._default_keepers_cost_dict[reward]

            keepers_reward_cost_dict[reward] = getattr(
                namespace, attr_name, default_value
            )

        for reward in fragmenttypes.CharBuffRewards:
            attr_name = f"fragment_{reward.name.lower()}_cost"
            default_value = cls._default_schala_cost_dict[reward]

            buff_cost_dict[reward] = getattr(
                namespace, attr_name, default_value
            )

        for reward in fragmenttypes.CharStatRewards:
            attr_name = f"fragment_{reward.name.lower()}_cost"
            default_value = cls._default_boost_cost_dict[reward]

            boost_cost_dict[reward] = getattr(
                namespace, attr_name, default_value
            )

            amt_attr_name = f"fragment_{reward.name.lower()}_amount"
            default_value = cls._default_boost_amount_dict[reward]
            boost_mag_dict[reward] = getattr(
                namespace, amt_attr_name,  default_value
            )

        return FragmentOptions(use_shops,
                               keepers_reward_cost_dict,
                               buff_cost_dict,
                               boost_cost_dict,
                               boost_mag_dict)
