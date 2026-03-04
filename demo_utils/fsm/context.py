import rclpy
from py_trees.trees import BehaviourTree
from py_trees.common import Status
from py_trees.blackboard import Blackboard
from demo_utils.interrupt.handler import InterruptHandler
from demo_utils import SingletonMeta
from demo_utils.fsm.errors import *
from trees import Topic
from trees.loading.loading_tree import build_loading

class Context(metaclass=SingletonMeta):
    """
    The Context defines the interface of interest to clients. It also maintains
    a reference to an instance of a State subclass, which represents the current
    state of the Context.
    """


    def __init__(self, state) -> None:
        self._state = None
        self.interrupt_handler = InterruptHandler()
        self.transition_to(state)

    def transition_to(self, state):
        """
        The Context allows changing the State object at runtime.
        """

        print(f"Context: Transition to {type(state).__name__}")
        if self._state is not None:
            self._state.active = False
            self._loading()
            self._state.shutdown() #Shutdowning old tree
            rclpy.shutdown()
        self._state = state #Updating current state
        self._state.context = self
        rclpy.init()
        self.start()
        self._state.active = True
        Blackboard.set(Topic.DEMO_TYPE.value, self._state.demo_type)

    """
    The Context delegates part of its behavior to the current State object.
    """

    def start(self):
        self._state.start()
    
    def run(self):
        self._state.run()
    
    def move(self, event):
        self._state.move(event)
    
    def shutdown(self):
        self._state.shutdown()
        rclpy.shutdown()
    
    @classmethod
    def get_current_context(cls):
        instance = cls._instances.get(cls, None)
        if instance is None:
            raise ContextNotInitilized()
        return instance
    
    @property
    def curr_state(self):
        return self._state
    
    def _loading(self):
        self._loading_tree = BehaviourTree(build_loading())
        while True:
            self._loading_tree.tick()
            if self._loading_tree.root.status != Status.RUNNING:
                break