import py_trees
from rclpy.action import ActionClient
from demo_utils.interrupt.events import InterruptEvent
from trees.utils import pre_tick_handler, post_tick_handler
from actions.action import FaceFollowingDoa
from trees.people_count.people_count_tree import build_people_count_tree
from trees import PERIOD
from demo_utils.interrupt.handler import InterruptHandler
import functools
import time
from demo_utils.fsm.context import Context
from demo_utils.fsm import DemoEvent
from demo_utils.interrupt.interface import Interrupt
from py_trees.blackboard import Blackboard
from trees.state.custom_nodes_state_tree import StateDescriber
from trees import Topic
    
class InterrputDoa(Interrupt):
    def __init__(self, doa_angle, client: ActionClient):
        super().__init__(InterruptEvent.DOA)
        self._client = client
        self._doa_angle = doa_angle
        self._state_describer = StateDescriber("State Describer", prefix="doa")
        self._state_describer.setup()
    
    def handle(self, *args, **kwargs):
        Blackboard.set(Topic.DOA.value, self._doa_angle)
        self._state_describer.tick_once()
        goal = FaceFollowingDoa.Goal(doa=int(self.doa_angle))
        response: FaceFollowingDoa.Result = self._client.send_goal(goal)
        Blackboard.unset(Topic.DOA.value)
        self._state_describer.shutdown()
        InterruptHandler().raise_interrupt(InterruptPeopleCount())
    
    @property
    def doa_angle(self):
        return self._doa_angle

class InterrputSocial(Interrupt):
    def __init__(self):
        super().__init__(InterruptEvent.SOCIAL)
        self.context = Context.get_current_context()

    def handle(self, *args, **kwargs):
        self.context.move(DemoEvent.SOCIAL)

class InterruptIdle(Interrupt):
    def __init__(self):
        super().__init__(InterruptEvent.STOP_DEMO)
    
    def handle(self, *args, **kwargs):
        Blackboard.set(Topic.IDLE.value, True)
        Blackboard.unset(Topic.RESPONSE.value)
        Blackboard.unset(Topic.TEXT.value)

class InterruptPeopleCount(Interrupt):

    def __init__(self):
        super().__init__(InterruptEvent.PEOPLE_COUNT)
        self._tree = self.get_people_count_tree()
    
    def get_people_count_tree(self):
        self._tree =  py_trees.trees.BehaviourTree(build_people_count_tree())
        self._tree.add_pre_tick_handler(pre_tick_handler)
        snapshot_visitor = py_trees.visitors.SnapshotVisitor()
        self._tree.add_post_tick_handler(functools.partial(post_tick_handler, snapshot_visitor))
        self._tree.visitors.append(snapshot_visitor)
        self._tree.setup()
        return self._tree

    def handle(self, *args, **kwargs):
        while True:
            self._tree.tick()
            status = self._tree.root.status
            if status != py_trees.common.Status.RUNNING:
                break
            time.sleep(PERIOD / 1000)
        self._tree.shutdown()