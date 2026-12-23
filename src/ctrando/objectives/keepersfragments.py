"""Module for Epoch Rewards"""

from ctrando.common import ctenums, memory

from ctrando.locations import scriptmanager
from ctrando.locations.locationevent import FunctionID as FID, LocationEvent
from ctrando.locations.eventcommand import EventCommand as EC, FuncSync as FS, Operation as OP
from ctrando.locations.eventfunction import EventFunction as EF

from ctrando.objectives import fragmentshoputils as fsu
from ctrando.objectives.fragmenttypes import EpochRewards

_reward_func_dict: dict[EpochRewards, FID] = {
    EpochRewards.EPOCH: FID.ACTIVATE,
    EpochRewards.FLIGHT: FID.TOUCH,
    EpochRewards.DARK_AGES_TIMEGAUGE: FID.ARBITRARY_0,
    EpochRewards.ALGETTY_PORTAL: FID.ARBITRARY_1,
    EpochRewards.APOCALYPSE_TIMEGAUGE: FID.ARBITRARY_2,
    EpochRewards.JUST_WIN: FID.ARBITRARY_3
}

_reward_str_dict: dict[EpochRewards, str] = {
    EpochRewards.EPOCH: "Gain Epoch",
    EpochRewards.FLIGHT: "Gain Flight",
    EpochRewards.DARK_AGES_TIMEGAUGE: "Dark Ages Timegauge",
    EpochRewards.ALGETTY_PORTAL: "Last Village Timegauge",
    EpochRewards.APOCALYPSE_TIMEGAUGE: "1999 Timegauge",
    EpochRewards.JUST_WIN: "Declare Victory"
}


def add_keepers_dome_fragment_shop(
        script_man: scriptmanager.ScriptManager,
        reward_cost_dict: dict[EpochRewards, int]
):
    script = script_man[ctenums.LocID.KEEPERS_DOME]
    result_addr = 0x7F0220
    frag_count_addr = 0x7F0224
    obj_id = 0xE
    reward_obj_id = make_reward_object(script, reward_cost_dict)

    reward_ordering = [x for x in EpochRewards if reward_cost_dict.get(x, 0) > 0]
    if not reward_ordering:
        return

    func = fsu.make_choice_event_function(
        script, obj_id, reward_cost_dict, _reward_str_dict,  reward_ordering, result_addr
    )
    func.add_if(
        EC.if_mem_op_value(result_addr, OP.EQUALS, len(reward_ordering)),
        EF().add(EC.return_cmd())
    )

    func.add(EC.get_item_count(ctenums.ItemID.BUCKETFRAG, frag_count_addr))
    for ind, reward in enumerate(reward_ordering):
        func.add_if(
            EC.if_mem_op_value(result_addr, OP.EQUALS, ind),
            EF().add_if_else(
                EC.if_mem_op_value(frag_count_addr, OP.LESS_THAN,
                                   reward_cost_dict[reward]),
                EF().add(EC.auto_text_box(
                    script.add_py_string("ERROR: Insufficient Materials.{null}")
                )),
                EF().add(EC.call_obj_function(reward_obj_id, _reward_func_dict[reward], 1, FS.HALT))
            )
        )

    new_act = (
        EF()
        .add(EC.play_sound(0x9e))
        .add(EC.pause(1))
        .add(EC.call_obj_function(0xF, FID.ARBITRARY_0, 3, FS.HALT))
        .add(EC.get_item_count(ctenums.ItemID.BUCKETFRAG, frag_count_addr))
        .add(EC.assign_mem_to_mem(
            frag_count_addr, memory.Memory.LOCEVENT_VALUE_STR_0, 1
        ))
        .add(EC.decision_box(
            script.add_py_string(
                "Enter Command.{line break}"
                "    Rename {epoch}{line break}"
                "    Fragment Shop (have {value 8} ){line break}"
                "    Exit{null}"
            ), 1, 3
        ))
        .add_if(
            EC.if_result_equals(1),
            EF()
            .add(EC.rename_epoch())
            .add(EC.call_obj_function(0xF, FID.ARBITRARY_0, 3, FS.HALT))
            .add(EC.play_sound(0x9F))
            .add(EC.return_cmd())
        )
        .add_if(
            EC.if_result_equals(3),
            EF()
            .add(EC.call_obj_function(0xF, FID.ARBITRARY_0, 3, FS.HALT))
            .add(EC.play_sound(0x9F))
            .add(EC.return_cmd())
        )
        .add_if(
            EC.if_result_equals(2),
            func
            .add(EC.call_obj_function(0xF, FID.ARBITRARY_0, 3, FS.HALT))
            .add(EC.play_sound(0x9F))
        ).add(EC.return_cmd())
    )
    script.set_function(0xE, FID.ACTIVATE, new_act)


def make_reward_object(
        script: LocationEvent,
        reward_cost_dict: dict[EpochRewards, int]
) -> int:
    reward_cost_dict.update({
        EpochRewards.EPOCH: 1,
        EpochRewards.FLIGHT: 2,
        EpochRewards.DARK_AGES_TIMEGAUGE: 3,
        EpochRewards.ALGETTY_PORTAL: 4,
        EpochRewards.APOCALYPSE_TIMEGAUGE: 5
    })
    obj_id = script.append_empty_object()
    script.set_function(obj_id, FID.STARTUP,
                        EF().add(EC.return_cmd()).add(EC.end_cmd()))

    func_id = _reward_func_dict[EpochRewards.EPOCH]
    cost = reward_cost_dict[EpochRewards.EPOCH]
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))

    epoch_func = (
        EF()
        .add_if_else(
            EC.if_flag(memory.Flags.EPOCH_OBTAINED_LOC),
            EF().add(EC.auto_text_box(
                script.add_py_string("Epoch already obtained.{null}")
            )),
            cost_fn
            .add(EC.set_flag(memory.Flags.EPOCH_OBTAINED_LOC))
            .add(EC.assign_val_to_mem(0x01F0, memory.Memory.EPOCH_MAP_LO, 2))
            .add(EC.auto_text_box(
                script.add_py_string("Epoch sent to Porre 1000.{null}")
            ))
        )
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, epoch_func)

    func_id = _reward_func_dict[EpochRewards.FLIGHT]
    cost = reward_cost_dict[EpochRewards.FLIGHT]
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))

    flight_func = (
        EF()
        .add_if(
            EC.if_not_flag(memory.Flags.EPOCH_OBTAINED_LOC),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("ERROR: Epoch not obtained.{null}")
            ))
            .add(EC.return_cmd())
        ).add_if(
            EC.if_flag(memory.Flags.OBTAINED_EPOCH_FLIGHT),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("ERROR: Epoch already flying.{null}")
            ))
            .add(EC.return_cmd())
        )
        .add(EC.set_flag(memory.Flags.OBTAINED_EPOCH_FLIGHT))
        .append(cost_fn)
        .add(EC.assign_val_to_mem(0xA0, memory.Memory.EPOCH_STATUS, 1))
        .add(EC.auto_text_box(
            script.add_py_string("Epoch Flight Enabled.{null}")
        ))
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, flight_func)

    func_id = _reward_func_dict[EpochRewards.DARK_AGES_TIMEGAUGE]
    cost = reward_cost_dict[EpochRewards.DARK_AGES_TIMEGAUGE]
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))

    da_timegauge_func = (
        EF().add_if(
            EC.if_flag(memory.Flags.HAS_DARK_AGES_TIMEGAUGE_ACCESS),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("ERROR: Era already unlocked.{null}")
            ))
            .add(EC.return_cmd())
        )
        .add(EC.set_flag(memory.Flags.HAS_DARK_AGES_TIMEGAUGE_ACCESS))
        .append(cost_fn)
        .add(EC.auto_text_box(
            script.add_py_string("{line break}    12,000BC added to {epoch}!{null}")
        ))
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, da_timegauge_func)

    func_id = _reward_func_dict[EpochRewards.ALGETTY_PORTAL]
    cost = reward_cost_dict[EpochRewards.ALGETTY_PORTAL]
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))
    lv_timegauge_func = (
        EF().add_if(
            EC.if_flag(memory.Flags.HAS_ALGETTY_PORTAL),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("ERROR: Era already unlocked.{null}")
            ))
            .add(EC.return_cmd())
        )
        .add(EC.set_flag(memory.Flags.HAS_ALGETTY_PORTAL))
        .append(cost_fn)
        .add(EC.auto_text_box(
            script.add_py_string("{line break}    Algetty Portal Unlocked!{null}")
        ))
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, lv_timegauge_func)

    func_id = _reward_func_dict[EpochRewards.APOCALYPSE_TIMEGAUGE]
    cost = reward_cost_dict.get(EpochRewards.APOCALYPSE_TIMEGAUGE, 0)
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))
    apoc_timegauge_func = (
        EF().add_if(
            EC.if_flag(memory.Flags.HAS_APOCALYPSE_TIMEGAUGE_ACCESS),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("ERROR: Era already unlocked.{null}")
            ))
            .add(EC.return_cmd())
        )
        .add(EC.set_flag(memory.Flags.HAS_APOCALYPSE_TIMEGAUGE_ACCESS))
        .append(cost_fn)
        .add(EC.auto_text_box(
            script.add_py_string("{line break}    1999 AD Added to Epoch!{null}")
        ))
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, apoc_timegauge_func)

    func_id = _reward_func_dict[EpochRewards.JUST_WIN]
    cost = reward_cost_dict.get(EpochRewards.JUST_WIN, 0)
    cost_fn = EF()
    for _ in range(cost):
        cost_fn.add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))
    apoc_timegauge_func = (
        EF()
        .append(cost_fn)
        .add(EC.auto_text_box(
            script.add_py_string("{line break}    You Win!{null}")
        ))
        .add(EC.darken(0x10))
        .add(EC.fade_screen())
        .add(EC.change_location(
            ctenums.LocID.ENDING_SELECTOR_052, 0, 0, 0,
            1, True
        ))
        .add(EC.return_cmd())
    )
    script.set_function(obj_id, func_id, apoc_timegauge_func)

    return obj_id