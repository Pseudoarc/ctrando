"""Common functions and data types for fragment shops"""
from collections.abc import Sequence
from dataclasses import dataclass
import typing

from ctrando.common import ctenums
from ctrando.locations.locationevent import FunctionID as FID, LocationEvent
from ctrando.locations.eventcommand import (
    EventCommand as EC, FuncSync as FS, Operation as OP,
    get_command
)
from ctrando.locations.eventfunction import EventFunction as EF

@dataclass
class DecBoxEntry:
    text: str
    start_line: int
    end_line: int


_T = typing.TypeVar("_T", )
def make_decboxes(
        cost_dict: dict[_T, int],
        heading_dict: dict[_T, str],
        option_order: Sequence[_T],  # Only used options
) -> list[DecBoxEntry]:
    """
    Makes a list of DecBoxEntries which will define user choices.  A "More"/"Cancel"
    is added as an option to all but the last/the last entry.
    :param cost_dict: A dict of reward -> fragment cost
    :param heading_dict: A dict of reward -> text to display for the options
    :param option_order: The order in which the options should be displayed.
    :return: A list of DecBoxEntry
    """
    dec_boxes: list[DecBoxEntry] = []
    cur_str = "   "
    num_rewards = 0
    for ind, reward in enumerate(option_order):
        heading = heading_dict[reward]
        cost = cost_dict[reward]
        cur_str += f"    {heading} ({cost}){{line break}}"
        if ind == len(option_order) - 1:
            cur_str += "    Cancel{null}"
            dec_boxes.append(DecBoxEntry(cur_str, 0, num_rewards + 1))
        elif (ind+1) % 3 == 0:
            cur_str += "    More{null}"
            dec_boxes.append(DecBoxEntry(cur_str, 0, num_rewards+1))
            cur_str = "   "
            num_rewards = 0
        else:
            num_rewards += 1

    return dec_boxes


def make_choice_event_function(
        script: LocationEvent,
        obj_id: int,
        reward_cost_dict: dict[_T, int],
        reward_heading_dict: dict[_T, str],
        reward_order: Sequence[_T],
        choice_addr: int = 0x7F0232,
):
    """
    Returns an EventFunction which presents decision boxes for each option in
    reward_order.  Puts the finally selected choice index in choice_addr.
    :param script: The script that the function will eventually be inserted into.
      This function will add strings to the script.
    :param obj_id: The object id where this function will eventually live.  Needed
      for result byte manipulation.
    :param reward_cost_dict: reward -> cost of reward dict needed to make decision boxes
    :param reward_heading_dict: reward -> name of reward for decision boxes
    :param reward_order: The order in which to display the options.
    :param choice_addr: Address which holds the index of the choice taken
    :return: An EventFunction which allows the user to choose a reward.  Stores the
      index of the option in reward_order in choice_addr.  If "Cancel" is chosen, a
      value of len(reward_order) is stored.
    """
    func = EF()

    dec_boxes = make_decboxes(
        reward_cost_dict, reward_heading_dict, reward_order
    )
    result_addr = 0x7F0A80 + 2 * obj_id

    for ind, dec_box in enumerate(dec_boxes):
        add_amt = 3*ind
        func.add(
            EC.decision_box(
                script.add_py_string(dec_box.text),
                dec_box.start_line,
                dec_box.end_line
            )
        )
        if ind == len(dec_boxes) - 1:
            (
                func
                .add(EC.assign_mem_to_mem(result_addr, choice_addr, 1))
                .add(EC.add(choice_addr, add_amt))
            )
        else:
            func.add_if_else(
                EC.if_result_equals(dec_box.end_line),
                EF(),
                EF()
                .add(EC.assign_mem_to_mem(result_addr, choice_addr, 1))
                .add(EC.add(choice_addr, add_amt))
                .jump_to_label(EC.jump_forward(), "reward")
            )
    func.set_label("reward")
    func.add(EC.pause(0))  # Needed because labels as last statement don't work.

    return func


# Put this on hold for now.  Seems like too many parameters that it's hard to standardize
def make_choice_resolution_function(
        script: LocationEvent,
        currency_item: ctenums.ItemID,
        reward_call_dict: dict[_T, EF],
        reward_cost_dict: dict[_T, int],
        reward_order: Sequence[_T],
        choice_addr: int,
        cost_addr: int,
        status_addr: int,
        currency_count_addr: int,
        insufficient_currency_str: str
) -> EF:
    """
    Makes an EventFunction that either performs the effect of the choice or
    complains about insufficent materials.
    :param script:  The script that the function will live in.  Needed for adding strings.
    :param currency_item: The ItemID to be used as currency
    :param reward_call_dict: A reward -> EF dictionary for what code to call for each option
    :param reward_cost_dict: A reward -> int dictionary for reward cost
    :param reward_order:  The order of rewards
    :param choice_addr: The address indicating an index into reward order
    :param cost_addr: The address which will hold the cost of the action taken
    :param status_addr: The address which holds success/error of action taken.
    :param currency_count_addr: A script address for holding the currency count
    :param insufficient_currency_str: The string to display when there are insufficent materials.
    :return: An EventFunction that adds the chosen reward
    """

    ret_func = EF()
    ret_func.add(EC.get_item_count(currency_item, currency_count_addr))
    ret_func.add(EC.reset_byte(status_addr))

    error_str_id = script.add_py_string(insufficient_currency_str)

    for ind, reward in enumerate(reward_order):
        cost = reward_cost_dict[reward]
        func = reward_call_dict[reward].copy()

        ret_func.add_if(
            EC.if_mem_op_value(choice_addr, OP.EQUALS, ind),
            EF()
            .add_if_else(
                EC.if_mem_op_value(currency_count_addr, OP.LESS_THAN, cost),
                EF()
                .add(EC.auto_text_box(error_str_id))
                .add(EC.assign_val_to_mem(2, status_addr, 2)),
                func
                .add(EC.assign_val_to_mem(cost, cost_addr, 1))
            )
        )

    return ret_func