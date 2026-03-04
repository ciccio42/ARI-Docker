from enum import IntEnum

class InterruptEvent(IntEnum):
    """
    Enum class used to list software interrupts
    """

    DOA = 0
    PEOPLE_COUNT = 1
    ROCK_PAPER_SCISSOR = 2
    SOCIAL = 3
    FORCE_EXIT = 4
    START_DEMO = 5
    STOP_DEMO = 6
    RESET_HEAD = 7
    CONNECT_FOUR = 8