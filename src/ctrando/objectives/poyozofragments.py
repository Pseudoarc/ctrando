"""Module to add fragment shops to poyozo dolls"""
import typing
from dataclasses import dataclass

from ctrando.common import ctenums, memory
from ctrando.characters import ctpcstats

from ctrando.locations import scriptmanager
from ctrando.locations.locationevent import FunctionID as FID, LocationEvent
from ctrando.locations.eventcommand import EventCommand as EC, FuncSync as FS, Operation as OP
from ctrando.locations.eventfunction import EventFunction as EF

from ctrando.objectives import fragmentshoputils as fsu
from ctrando.objectives.fragmenttypes import CharStatRewards

@dataclass(frozen=True)
class _PoyozoEntry:
    loc_id: ctenums.LocID
    obj_id: int


# Note, returns are always in the subsequent touch function
_char_poyozo_dict: dict[ctenums.CharID, _PoyozoEntry] = {
    ctenums.CharID.CRONO: _PoyozoEntry(ctenums.LocID.CRONOS_ROOM, 0x12),
    ctenums.CharID.MARLE: _PoyozoEntry(ctenums.LocID.QUEENS_ROOM_1000, 0xA),
    ctenums.CharID.LUCCA: _PoyozoEntry(ctenums.LocID.LUCCAS_ROOM, 0x8),
    ctenums.CharID.ROBO: _PoyozoEntry(ctenums.LocID.PROTO_DOME, 0x9),
    ctenums.CharID.FROG: _PoyozoEntry(ctenums.LocID.FROGS_BURROW, 0xD),
    ctenums.CharID.AYLA: _PoyozoEntry(ctenums.LocID.IOKA_CHIEFS_HUT, 0xE),
    ctenums.CharID.MAGUS: _PoyozoEntry(ctenums.LocID.NORTH_CAPE, 0x11)
}


_boost_fid_dict: dict[CharStatRewards, FID] = {
    CharStatRewards.POWER_BOOST: FID.ARBITRARY_0,
    CharStatRewards.MAGIC_BOOST: FID.ARBITRARY_1,
    CharStatRewards.HIT_BOOST: FID.ARBITRARY_2,
    CharStatRewards.STAMINA_BOOST: FID.ARBITRARY_3,
    CharStatRewards.MDEF_BOOST: FID.ARBITRARY_4,
    CharStatRewards.HP_BOOST: FID.ARBITRARY_5,
    CharStatRewards.MP_BOOST: FID.ARBITRARY_6,
    CharStatRewards.SPEED_BOOST: FID.ARBITRARY_7,
}

_boost_stat_dict: dict[CharStatRewards, ctpcstats.PCStat] = {
    CharStatRewards.POWER_BOOST: ctpcstats.PCStat.POWER,
    CharStatRewards.MAGIC_BOOST: ctpcstats.PCStat.MAGIC,
    CharStatRewards.HIT_BOOST: ctpcstats.PCStat.HIT,
    CharStatRewards.STAMINA_BOOST: ctpcstats.PCStat.STAMINA,
    CharStatRewards.MDEF_BOOST: ctpcstats.PCStat.MAGIC_DEFENSE,
    CharStatRewards.SPEED_BOOST: ctpcstats.PCStat.SPEED,
}


_base_stat_offset_dict: dict[ctpcstats.PCStat, int] = ctpcstats.StatBlock.get_base_stat_offset_dict()
_cur_stat_offset_dict: dict[ctpcstats.PCStat, int] = ctpcstats.StatBlock.get_cur_stat_offset_dict()

def make_stat_boost_ef(
        char_id: ctenums.CharID,
        script: LocationEvent,
        stat: ctpcstats.PCStat,
        boost_amt: int,
        stat_max: int,
        temp_addr: int,
        status_addr: int,
) -> EF:
    base_stat_addr =  0x7E2600 + char_id*0x50 + _base_stat_offset_dict[stat]
    cur_stat_addr = 0x7E2600 + char_id*0x50 + _cur_stat_offset_dict[stat]

    char_name_str = f"{{{str(char_id.name.lower())}}}"
    stat_name_str = stat.name.replace("_", " ").title()
    str_id = script.add_py_string(
        f"{{line break}}    {char_name_str}'s {stat_name_str} Increased!{{null}}"
    )

    ret_fn = EF()
    (
        ret_fn
        .add(EC.assign_mem_to_mem(cur_stat_addr, temp_addr, 1))
        .add_if_else(
            EC.if_mem_op_value(temp_addr, OP.GREATER_OR_EQUAL, stat_max),
            EF()
            .add(EC.set_byte(status_addr)),
            EF()
            .add(EC.add(temp_addr, boost_amt))
            .add_if(
                EC.if_mem_op_value(temp_addr, OP.GREATER_OR_EQUAL, stat_max),
                EF().add(EC.assign_val_to_mem(stat_max, temp_addr, 1))
                .add(EC.reset_byte(status_addr))
            )
            .add(EC.assign_mem_to_mem(temp_addr, cur_stat_addr, 1))
            .add(EC.assign_mem_to_mem(base_stat_addr, temp_addr, 1))
            .add(EC.add(temp_addr, boost_amt))
            .add(EC.assign_mem_to_mem(temp_addr, base_stat_addr, 1))
            .add(EC.auto_text_box(str_id))
        ).add(EC.return_cmd())
    )

    return ret_fn


def make_hp_mp_boost_ef(
        char_id: ctenums.CharID,
        script: LocationEvent,
        stat: typing.Literal["hp", "mp"],
        boost_amt: int,
        temp_addr: int,
        status_addr: int,
):
    if stat == "hp":
        offset = 5
        stat_max = 999
    elif stat == "mp":
        offset = 9
        stat_max = 99
    else:
        raise ValueError

    stat_addr = 0x7E2600 + char_id * 0x50 + offset

    char_name_str = f"{{{str(char_id.name.lower())}}}"
    str_id = script.add_py_string(
        f"{{line break}}    {char_name_str}'s {stat.upper()} Increased!{{null}}"
    )

    ret_fn = EF()
    (
        ret_fn
        .add(EC.assign_mem_to_mem(stat_addr, temp_addr, 2))
        .add_if_else(
            EC.if_mem_op_value(temp_addr, OP.GREATER_OR_EQUAL, stat_max, 2),
            EF()
            .add(EC.set_byte(status_addr)),
            EF()
            .add(EC.add(temp_addr, boost_amt))
            .add_if(
                EC.if_mem_op_value(temp_addr, OP.GREATER_OR_EQUAL, stat_max, 2),
                EF().add(EC.assign_val_to_mem(stat_max, temp_addr, 2))
                .add(EC.reset_byte(status_addr))
            )
            .add(EC.assign_mem_to_mem(temp_addr, stat_addr, 2))
            .add(EC.auto_text_box(str_id))
        ).add(EC.return_cmd())
    )

    return ret_fn


def add_reward_object(
        script_manager: scriptmanager.ScriptManager,
        char_id: ctenums.CharID,
        boost_mag_dict: dict[CharStatRewards, int],
        stat_max_dict: dict[CharStatRewards, int],
        temp_addr: int,
        status_addr: int
) -> int:
    """
    Creates an object with functions for giving stat boosts to a script.
    :param script_manager: ScriptManager to grab the appropriate script from depending
                           on the char_id
    :param char_id: The character whose reward object is being added
    :param boost_mag_dict: A dictionary of CharStatRewards -> int giving the amount of
                           the boost.
    :param stat_max_dict: A dictionary of CharStatRewards -> int giving the maximum
                          amount that the stat can be boosted
    :param temp_addr: A script address used for temporary calculations
    :param status_addr: A script address
    :return: The object id of the created object
    """
    poyozo_data = _char_poyozo_dict[char_id]
    script = script_manager[poyozo_data.loc_id]

    obj_id = script.append_empty_object()
    script.set_function(
        obj_id, FID.STARTUP,
        EF().add(EC.return_cmd()).add(EC.end_cmd())
    )
    script.set_function(obj_id, FID.ACTIVATE, EF().add(EC.return_cmd()))
    script.set_function(obj_id, FID.TOUCH, EF().add(EC.return_cmd()))

    for boost, fid in _boost_fid_dict.items():
        max_val = stat_max_dict[boost]
        boost_amt = boost_mag_dict[boost]
        if boost == CharStatRewards.HP_BOOST:
            func = make_hp_mp_boost_ef(char_id, script, "hp", boost_amt, temp_addr, status_addr)
        elif boost == CharStatRewards.MP_BOOST:
            func = make_hp_mp_boost_ef(char_id, script, "mp", boost_amt, temp_addr, status_addr)
        else:
            pc_stat =  _boost_stat_dict[boost]
            func = make_stat_boost_ef(char_id, script, pc_stat, boost_amt, max_val, temp_addr, status_addr)

        script.set_function(obj_id, fid, func)

    return obj_id


def add_char_poyozo_fragment_shop(
        char_id: ctenums.CharID,
        script_manager: scriptmanager.ScriptManager,
        boost_cost_dict: dict[CharStatRewards, int],
        boost_mag_dict: dict[CharStatRewards, int],
        stat_max_dict: dict[CharStatRewards, int],
) -> None:
    """
    Add a poyozo fragment shop for the given char_id
    :param char_id: The character to add a shop for
    :param script_manager: A ScriptManager to grab the right script from
    :param boost_cost_dict: A dictionary CharStatReward -> int for the fragment costs
    :param boost_mag_dict: A dictionary CharStatReward -> int for the amount by which to
                           boost the stat
    :param stat_max_dict: A dictionary CharStatReward -> int for the max of each stat
    :return: Nothing
    """

    reward_temp_addr = 0x7F0230
    reward_status_addr = 0x7F0232
    choice_addr = 0x7F0236
    fragment_count_addr = 0x7F0238
    cost_addr = 0x7F023A

    reward_order = [
        reward for reward in CharStatRewards
        if boost_mag_dict.get(reward, 0) > 0
    ]
    if not reward_order:
        return

    obj_id = add_reward_object(script_manager, char_id, boost_mag_dict, stat_max_dict,
                               reward_temp_addr, reward_status_addr)

    poyozo_data = _char_poyozo_dict[char_id]
    script = script_manager[poyozo_data.loc_id]

    # Return is always in the touch function after
    activate_func = script.get_function(poyozo_data.obj_id, FID.ACTIVATE)

    base_headings: dict[CharStatRewards, str] = {
        CharStatRewards.POWER_BOOST: "Power +",
        CharStatRewards.MAGIC_BOOST: "Magic +",
        CharStatRewards.HIT_BOOST: "Hit +",
        CharStatRewards.STAMINA_BOOST: "Stamina +",
        CharStatRewards.MDEF_BOOST: "Magic Defense +",
        CharStatRewards.HP_BOOST: "HP +",
        CharStatRewards.MP_BOOST: "MP +",
        CharStatRewards.SPEED_BOOST: "Speed +",
    }

    heading_dict = {
        reward: base_headings[reward] + str(boost_mag_dict[reward])
        for reward in reward_order
    }

    shop_func = fsu.make_choice_event_function(
        script, poyozo_data.obj_id, boost_cost_dict, heading_dict, reward_order, choice_addr
    )
    shop_func.add(EC.get_item_count(ctenums.ItemID.BUCKETFRAG, fragment_count_addr))

    error_str_id = script.add_py_string("Insufficient {item}s.{null}")
    already_have_id = script.add_py_string(
        "Stat already maxed.{null}"
    )

    for ind, reward in enumerate(reward_order):
        cost = boost_cost_dict[reward]
        fid = _boost_fid_dict[reward]
        shop_func.add_if(
            EC.if_mem_op_value(choice_addr, OP.EQUALS, ind),
            EF()
            .add_if_else(
                EC.if_mem_op_value(fragment_count_addr, OP.LESS_THAN, cost),
                EF()
                .add(EC.assign_val_to_mem(ctenums.ItemID.BUCKETFRAG, 0x7F0200,1))
                .add(EC.auto_text_box(error_str_id)),
                EF()
                .add(EC.assign_val_to_mem(cost, cost_addr, 1))
                .add(EC.call_obj_function(obj_id, fid, 1, FS.HALT))
            )
        )
    shop_func.add_if(
        EC.if_mem_op_value(choice_addr, OP.EQUALS, len(reward_order)),
        EF().jump_to_label(EC.jump_forward(), "end")
    )
    shop_func.add_if(
        EC.if_mem_op_value(reward_status_addr, OP.GREATER_THAN, 0),
        EF().add(EC.auto_text_box(already_have_id))
        .jump_to_label(EC.jump_forward(), "end")
    )

    (
        shop_func
        .set_label("cost_loop")
        .add_if(
            EC.if_mem_op_value(cost_addr, OP.GREATER_THAN, 0),
            EF().add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))
            .add(EC.decrement_mem(cost_addr))
            .jump_to_label(EC.jump_back(), "cost_loop")
        ).set_label("end")
        .add(EC.set_explore_mode(True))
    )

    activate_func = (
        EF().add(EC.set_explore_mode(False))
        .append(activate_func)
        .append(shop_func)
    )

    script.set_function(poyozo_data.obj_id, FID.ACTIVATE, activate_func)


def add_all_poyozo_shops(
        script_manager: scriptmanager.ScriptManager,
        boost_cost_dict: dict[CharStatRewards, int],
        boost_mag_dict: dict[CharStatRewards, int],
        mdef_level_cap: int
):

    boost_mag_dict.update(
        {
            CharStatRewards.POWER_BOOST: 5,
            CharStatRewards.MAGIC_BOOST: 3,
            CharStatRewards.HIT_BOOST: 5,
            CharStatRewards.STAMINA_BOOST: 5,
            CharStatRewards.MDEF_BOOST: 3,
            CharStatRewards.HP_BOOST: 50,
            CharStatRewards.MP_BOOST: 10,
            CharStatRewards.SPEED_BOOST: 1,
        }
    )

    boost_cost_dict.update(
         {
             CharStatRewards.POWER_BOOST: 1,
             CharStatRewards.MAGIC_BOOST: 1,
             CharStatRewards.HIT_BOOST: 1,
             CharStatRewards.STAMINA_BOOST: 1,
             CharStatRewards.MDEF_BOOST: 2,
             CharStatRewards.HP_BOOST: 2,
             CharStatRewards.MP_BOOST: 2,
             CharStatRewards.SPEED_BOOST: 1,
         }
     )

    boost_max_dict: dict[CharStatRewards, int] ={
        CharStatRewards.POWER_BOOST: 99,
        CharStatRewards.MAGIC_BOOST: 99,
        CharStatRewards.HIT_BOOST: 99,
        CharStatRewards.STAMINA_BOOST: 99,
        CharStatRewards.MDEF_BOOST: mdef_level_cap,
        CharStatRewards.HP_BOOST: 999,
        CharStatRewards.MP_BOOST: 99,
        CharStatRewards.SPEED_BOOST: 16,
    }

    for char_id in ctenums.CharID:
        add_char_poyozo_fragment_shop(char_id, script_manager, boost_cost_dict,
                                      boost_mag_dict, boost_max_dict)