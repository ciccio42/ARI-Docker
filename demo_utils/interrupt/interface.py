from abc import ABC, abstractmethod
from demo_utils.interrupt.events import InterruptEvent

class Interrupt (ABC):
    def __init__(self, interrupt_key: InterruptEvent):
        self.interrupt_key = interrupt_key
        
    def __hash__(self) -> int:
        return hash(self.interrupt_key)
    
    def __eq__(self, other):
        if isinstance(other, Interrupt):
            return self.interrupt_key == other.interrupt_key
        return False
    
    @abstractmethod
    def handle(self, *args, **kwargs):
        raise NotImplementedError
    
    def __call__(self, *args, **kwargs):
        return self.handle(*args, **kwargs)
    
    @property
    def doa_angle(self):
        return self._doa_angle