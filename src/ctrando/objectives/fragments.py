"""Module for Implementing Fragment Rewards"""
from ctrando.arguments import fragmentoptions
from ctrando.locations import scriptmanager
from ctrando.objectives import schalafragments, keepersfragments, poyozofragments


def add_all_fragment_shops(
        script_manager: scriptmanager.ScriptManager,
        fragment_options: fragmentoptions.FragmentOptions,
        mdef_levelup_cap: int
):
    keepersfragments.add_keepers_dome_fragment_shop(
        script_manager, fragment_options.keepers_reward_cost_dict)
    schalafragments.add_schala_buff_shop(
        script_manager, fragment_options.buff_cost_dict)
    poyozofragments.add_all_poyozo_shops(
        script_manager, fragment_options.boost_cost_dict,
        fragment_options.boost_mag_dict, mdef_levelup_cap
    )