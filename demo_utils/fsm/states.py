from abc import ABC, abstractmethod
from py_trees.behaviour import Behaviour
from py_trees.trees import BehaviourTree
from py_trees.blackboard import Blackboard
from trees.social.asd_dialogue_tree import build_asd_dialogue_tree
from trees.rock_paper_scissor.rock_paper_scissor_tree import build_rock_paper_scissor_tree
from trees.connect_four.connect_four_tree import build_connect_four_tree
from trees import PERIOD
import py_trees
import functools
from trees.utils import *
from time import sleep
from demo_utils.fsm.errors import TransitionNotAllowed
from demo_utils.fsm.context import Context
from demo_utils.fsm import DemoType, DemoEvent
from trees import Topic

class State(ABC):
    """
    The base State class declares methods that all Concrete State should
    implement and also provides a backreference to the Context object,
    associated with the State. This backreference can be used by States to
    transition the Context to another State.
    """

    tree: BehaviourTree = None
    demo_type: DemoType

    def __init__(self, demo_type: DemoType) -> None:
        super().__init__()
        self._demo_type = demo_type
        self._active = False

    @property
    def context(self) -> Context:
        return self._context

    @property
    def active(self):
        return self._active
    
    @property
    def demo_type(self):
        return self._demo_type
    
    @active.setter
    def active(self, x):
        self._active = x

    @context.setter
    def context(self, context: Context) -> None:
        self._context = context

    @abstractmethod
    def start(self) -> None:
        raise NotImplementedError
    
    @abstractmethod
    def move(self) -> None:
        raise NotImplementedError
    
    def run(self):
        if self.tree is None:
            raise Exception
        if self._active:
            self.tree.tick()
        sleep(PERIOD / 1000)
    
    def shutdown(self):
        if self.tree is not None:
            self.tree.interrupt()
            self.tree.shutdown()
            Blackboard.clear()
    
    def build_tree(self, behaviour: Behaviour) -> BehaviourTree:
        behaviour_tree = BehaviourTree(behaviour)
        display_tree(behaviour, "ASD Dialogue Tree + Init")
        behaviour_tree.add_pre_tick_handler(pre_tick_handler)
        behaviour_tree.visitors.append(py_trees.visitors.DebugVisitor())
        snapshot_visitor = py_trees.visitors.SnapshotVisitor()
        behaviour_tree.add_post_tick_handler(functools.partial(post_tick_handler, snapshot_visitor))
        behaviour_tree.add_post_tick_handler(self.context.interrupt_handler)
        behaviour_tree.visitors.append(snapshot_visitor)
        return behaviour_tree

"""
Concrete States implement various behaviors, associated with a state of the
Context.
"""
class SocialDemoState(State):

    def __init__(self):
        super().__init__(DemoType.SOCIAL)

    def start(self) -> None:
        root = build_asd_dialogue_tree()
        self.tree = self.build_tree(root)
        self.tree.setup()

    def move(self, event: DemoEvent):
        if event == DemoEvent.ROCK_PAPER_SCISSOR:
            self.context.transition_to(RockPaperScissorState())
        elif event == DemoEvent.CONNECT_FOUR:
            self.context.transition_to(ConnectFourState())
        elif event == DemoEvent.SOCIAL:
            self.context.transition_to(SocialDemoState())
        else:
            raise TransitionNotAllowed

class RockPaperScissorState(State):

    def __init__(self) -> None:
        super().__init__(DemoType.ROCK_PAPER_SCISSOR)

    def start(self):
        root = build_rock_paper_scissor_tree()
        self.tree = self.build_tree(root)
        self.tree.setup()

    def move(self, event: DemoEvent):
        if event == DemoEvent.SOCIAL:
            self.context.transition_to(SocialDemoState())
        elif event == DemoEvent.ROCK_PAPER_SCISSOR:
            self.context.transition_to(RockPaperScissorState())
        else:
            raise TransitionNotAllowed
        
class ConnectFourState(State):

    def __init__(self) -> None:
        super().__init__(DemoType.CONNECT_FOUR)

    def start(self):
        root = build_connect_four_tree()
        self.tree = self.build_tree(root)
        self.tree.setup()
    
    def move(self, event: DemoEvent):
        if event == DemoEvent.SOCIAL:
            self.context.transition_to(SocialDemoState())
        elif event == DemoEvent.CONNECT_FOUR:
            self.context.transition_to(ConnectFourState())
        else:
            raise TransitionNotAllowed
