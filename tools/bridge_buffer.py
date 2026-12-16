"""Host-side bounded FIFO; overflow stops capture rather than dropping frames."""
from collections import deque

class FrameQueue:
    def __init__(self,capacity):
        if not isinstance(capacity,int) or capacity<=0:
            raise ValueError("invalid capacity")
        self.capacity=capacity
        self.used=0
        self.frames=deque()
        self.next_id=0
        self.failed=False

    def push(self,frame_id,data):
        if self.failed:
            raise RuntimeError("queue stopped")
        if frame_id!=self.next_id or not isinstance(data,bytes) or not data or len(data)>self.capacity-self.used:
            self.failed=True
            raise ValueError("invalid frame or queue overflow")
        self.frames.append((frame_id,data))
        self.used+=len(data)
        self.next_id+=1

    def pop(self):
        if not self.frames:
            return None
        frame=self.frames.popleft()
        self.used-=len(frame[1])
        return frame
