"""Module for Schala Fragment Shop"""
from collections.abc import Sequence
import typing
from dataclasses import dataclass

from ctrando.common import ctenums

from ctrando.locations import scriptmanager
from ctrando.locations.locationevent import FunctionID as FID, LocationEvent
from ctrando.locations.eventcommand import (
    EventCommand as EC, FuncSync as FS, Operation as OP,
    get_command
)
from ctrando.locations.eventfunction import EventFunction as EF
from ctrando.objectives.fragmenttypes import CharBuffRewards
from ctrando.objectives import fragmentshoputils as fsu

_buff_fid_dict: dict[CharBuffRewards, FID] = {
    CharBuffRewards.HASTE: FID.ARBITRARY_0,
    CharBuffRewards.MASTERS_CROWN: FID.ARBITRARY_1,
    CharBuffRewards.GREENDREAM: FID.ARBITRARY_2,
    CharBuffRewards.STATUS: FID.ARBITRARY_3,
    CharBuffRewards.SHIELD: FID.ARBITRARY_4,
    CharBuffRewards.BARRIER: FID.ARBITRARY_5,
}

_buff_heading_dict: dict[CharBuffRewards, str] = {
    CharBuffRewards.HASTE: "Permanent Haste",
    CharBuffRewards.MASTERS_CROWN: "+25% Damage (Crown)",
    CharBuffRewards.GREENDREAM: "Auto-revive",
    CharBuffRewards.STATUS: "Status Protection",
    CharBuffRewards.SHIELD: "Permanent Shield",
    CharBuffRewards.BARRIER: "Permanent Barrier",
}



def make_simple_buff_func(
        stat_start_addr: int,
        buff_byte_offset: int,
        buff_bitmask: int,
        temp_addr: int = 0x7F0230,
        result_byte: int = 0x7F0232
) -> EF:
    target_byte = stat_start_addr + buff_byte_offset
    func = (
        EF()
        .add(EC.assign_mem_to_mem(target_byte, temp_addr, 1))
        .add_if(
            EC.if_mem_op_value(temp_addr, OP.BITWISE_AND_NONZERO, buff_bitmask),
            EF()
            .add(EC.set_byte(result_byte))
            .add(EC.return_cmd())
        )
        .add(EC.set_reset_bits(temp_addr, buff_bitmask, True))
        .add(EC.reset_byte(result_byte))
        .add(EC.assign_mem_to_mem(temp_addr, target_byte, 1))
        .add(EC.return_cmd())
    )

    return func


@dataclass
class DecBoxEntry:
    text: str
    start_line: int
    end_line: int


@dataclass()
class RewardData:
    heading_str: str
    obtain_str: str


@dataclass()
class _BuffData:
    offset: int
    bitmask: int


_buff_data_dict: dict[CharBuffRewards, _BuffData] = {
    CharBuffRewards.HASTE: _BuffData(0x25, 0x80),
    CharBuffRewards.MASTERS_CROWN: _BuffData(0x24, 0x80),
    CharBuffRewards.GREENDREAM: _BuffData(0x22, 0x80),
    CharBuffRewards.STATUS: _BuffData(0x23, 0xFF),
    CharBuffRewards.SHIELD: _BuffData(0x26, 0x04),
    CharBuffRewards.BARRIER: _BuffData(0x26, 0x40),
}


_T = typing.TypeVar("_T")

def insert_shop_activation_function(
        script: LocationEvent,
        obj_id: int,
        reward_cost_dict: dict[_T, int],
        reward_heading_dict: dict[_T, str],
        reward_order: Sequence[_T],
        fn_return_addr: int = 0x7F0232,
        choice_addr: int = 0x7F0232,
        cost_addr: int = 0x7F0234,
        frag_count_addr: int = 0x7F0236
):
    reduced_order = [x for x in reward_order if reward_cost_dict.get(x, 0) > 0]

    if not reduced_order:
        return


    func = (
        EF()
        .add(EC.set_explore_mode(False))
        .add(EC.set_own_facing_pc(0))
        .add(EC.assign_val_to_mem(ctenums.ItemID.BUCKETFRAG, 0x7F0200, 1))
        .add(EC.auto_text_box(
            script.add_py_string(
                "SCHALA: If you have any {item}s, I{line break}"
                "can grant you power, {pc1}.{line break}"
                "What do you want?{null}"
            )
        ))
    )

    func.append(fsu.make_choice_event_function(
        script, obj_id, reward_cost_dict, reward_heading_dict, reduced_order, choice_addr
    ))

    func.add(EC.get_item_count(ctenums.ItemID.BUCKETFRAG, frag_count_addr))

    error_str = "Insufficient Fragments. {null}"
    error_str_ind = script.add_py_string(error_str)

    for ind, reward in enumerate(reduced_order):
        cost = reward_cost_dict[reward]
        fid = _buff_fid_dict[reward]
        func.add_if(
            EC.if_mem_op_value(choice_addr, OP.EQUALS, ind),
            EF()
            .add_if_else(
                EC.if_mem_op_value(frag_count_addr, OP.LESS_THAN, cost),
                EF()
                .add(EC.auto_text_box(error_str_ind))
                .jump_to_label(EC.jump_forward(), "end"),
                EF()
                .add(EC.assign_val_to_mem(cost, cost_addr, 1))
                .add(EC.call_pc_function(0, fid, 1, FS.HALT))
            )
        )

    last_opt_val = len(reduced_order)
    func.add_if(
        EC.if_mem_op_value(choice_addr, OP.EQUALS, last_opt_val),
        EF().jump_to_label(EC.jump_forward(), "end")
    )

    (
        func.add_if_else(
            EC.if_mem_op_value(fn_return_addr, OP.GREATER_THAN, 0),
            EF()
            .add(EC.auto_text_box(
                script.add_py_string("You already have that. {null}")
            )),
            EF()
            .add(EC.play_animation(6))
            .add(EC.play_sound(0x88))
            .add(get_command(b'\xF1\x9F\x01'))
            .add(EC.generic_command(0xF3))
            .add(get_command(b'\xF1\x00'))
            .add(EC.play_sound(0x03))
            .add(EC.play_animation(0))
            .add(EC.auto_text_box(
                script.add_py_string("Buff granted to {pc1}{null}")
            ))
            .set_label("cost_loop")
            .add_if(
                EC.if_mem_op_value(cost_addr, OP.GREATER_THAN, 0),
                EF()
                .add(EC.remove_item(ctenums.ItemID.BUCKETFRAG))
                .add(EC.decrement_mem(cost_addr))
                .jump_to_label(EC.jump_back(), "cost_loop")
            )
        )
        .set_label("end")
        .add(EC.set_own_facing("up"))
        .add(EC.set_explore_mode(True))
        .add(EC.return_cmd())
    )

    func.get_bytearray()
    script.set_function(obj_id, FID.ACTIVATE, func)



def make_pc_arbs(
        script: LocationEvent,
        char_obj_id_dict: dict[ctenums.CharID, int],
        temp_addr: int = 0x7F0230,
        result_addr: int = 0x7F0232
):
    for (char_id, obj_id) in char_obj_id_dict.items():
        stat_start_addr = 0x7E2600 + 0x50*char_id

        for buff, buff_data in _buff_data_dict.items():
            func = make_simple_buff_func(
                stat_start_addr, buff_data.offset, buff_data.bitmask,
                temp_addr, result_addr
            )
            fid = _buff_fid_dict[buff]
            script.set_function(obj_id, fid, func)



def add_schala_buff_shop(
        script_manager: scriptmanager.ScriptManager,
        buff_price_dict: dict[CharBuffRewards, int],
):
    script = script_manager[ctenums.LocID.ZEAL_PALACE_SCHALAS_ROOM]
    schala_obj_id = 8

    temp_addr = 0x7F0230
    result_addr = 0x7F0232
    cost_addr = 0x7F0234
    frag_count_addr = 0x7F0236

    buff_price_dict.update({
        CharBuffRewards.HASTE: 4,
        CharBuffRewards.BARRIER: 1,
        CharBuffRewards.SHIELD: 2,
        CharBuffRewards.GREENDREAM: 3,
        CharBuffRewards.STATUS: 2
    })

    pc_obj_id_dict = {ctenums.CharID(x): x+1 for x in range(7)}
    make_pc_arbs(script, pc_obj_id_dict, temp_addr, result_addr)
    insert_shop_activation_function(
        script, schala_obj_id, buff_price_dict, _buff_heading_dict,
        list(CharBuffRewards),
        result_addr, result_addr, cost_addr, frag_count_addr
    )
    script.set_function(schala_obj_id, FID.TOUCH, EF().add(EC.return_cmd()))

