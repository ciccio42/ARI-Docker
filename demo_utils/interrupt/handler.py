from abc import ABC

from enum import Enum
from typing import Any
from demo_utils import SingletonMeta

class InterruptHandler(metaclass=SingletonMeta):
    
    def __init__(self):
        self._interrupt_queue = []
    
    def raise_interrupt (self, interrupt):
        if interrupt not in self._interrupt_queue:
            self._interrupt_queue.append(interrupt)
    
    def handle(self, behaviour_tree):
        for interrupt in self._interrupt_queue:
            interrupt()
        self._interrupt_queue = []
    
    def __call__(self, behaviour_tree):
        self.handle(behaviour_tree)
        