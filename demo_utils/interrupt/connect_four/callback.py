from demo_utils.interrupt.events import InterruptEvent
from demo_utils.fsm.context import Context
from demo_utils.fsm import DemoEvent
from demo_utils.interrupt.interface import Interrupt
from py_trees.trees import BehaviourTree
from py_trees.common import *
from trees.connect_four.exit_game_tree import build_exit_game_tree

class InterruptConnectFour(Interrupt):
    """
    Handles the interruption to start the Connect Four game when the respective event is triggered.
    """

    def __init__(self):
        super().__init__(InterruptEvent.CONNECT_FOUR)
        self.context: Context = Context.get_current_context()

    def handle(self, *args, **kwargs):
        """
        Triggered when the CONNECT_FOUR interrupt event occurs.

        Moves the context to the CONNECT_FOUR event, switching to the ConnectFourState.
        """
        self.context.move(DemoEvent.CONNECT_FOUR)


class InterruptConnectFourForceExit(Interrupt):
    """
    Handles a forced exit from the Connect Four game when the respective event is triggered.
    Utilizes a Behaviour Tree to manage the exit process.
    """

    def __init__(self):
        super().__init__(InterruptEvent.FORCE_EXIT)
        self.context: Context = Context.get_current_context()
        self._tree = BehaviourTree(build_exit_game_tree("connect_four/exit"))
        self._tree.setup()

    def handle(self, *args, **kwargs):
        """
        Triggered when the FORCE_EXIT interrupt event occurs.

        Executes the Behaviour Tree for the exit process until it completes.
        Once completed, shuts down the tree and moves the context to the SOCIAL event,
        switching to the SocialDemoState.
        """
        while True:
            self._tree.tick()
            if self._tree.root.status != Status.RUNNING:
                break
        self._tree.shutdown()
        self.context.move(DemoEvent.SOCIAL)
