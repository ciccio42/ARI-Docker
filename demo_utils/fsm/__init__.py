from enum import IntEnum, Enum

class DemoEvent(IntEnum):
    SOCIAL = 0
    ROCK_PAPER_SCISSOR = 1
    CONNECT_FOUR = 2

class DemoType(Enum):
    """
    Enum class listing the type of demo allowed.
    """

    SOCIAL = "social"
    """
    Key for *social* demo.
    """

    ROCK_PAPER_SCISSOR = "rock_paper_scissor"
    """
    Key for *rock paper scissor* demo.
    """
    
    CONNECT_FOUR = "connect_four"
    """
    Key for *connect_four* demo.
    """