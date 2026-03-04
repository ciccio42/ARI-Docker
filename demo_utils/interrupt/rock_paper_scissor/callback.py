from demo_utils.interrupt.events import InterruptEvent
from demo_utils.fsm.context import Context
from demo_utils.fsm import DemoEvent
from demo_utils.interrupt.interface import Interrupt
from py_trees.trees import BehaviourTree
from py_trees.common import *
from trees.rock_paper_scissor.exit_game_tree import build_exit_game_tree

class InterrputRockPaperScissor(Interrupt):
    def __init__(self):
        super().__init__(InterruptEvent.ROCK_PAPER_SCISSOR)
        self.context: Context = Context.get_current_context()
    
    def handle(self, *args, **kwargs):
        self.context.move(DemoEvent.ROCK_PAPER_SCISSOR)

class InterruptForceExit(Interrupt):
    def __init__(self):
        super().__init__(InterruptEvent.FORCE_EXIT)
        self.context: Context = Context.get_current_context()
        self._tree = BehaviourTree(build_exit_game_tree("rock_paper_scissor/exit"))
        self._tree.setup()
    
    def handle(self, *args, **kwargs):
        while True:
            self._tree.tick()
            if self._tree.root.status != Status.RUNNING:
                break
        self._tree.shutdown()
        self.context.move(DemoEvent.SOCIAL)