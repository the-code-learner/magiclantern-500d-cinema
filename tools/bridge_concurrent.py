"""Host-only concurrent bridge. No camera access."""
import hashlib
import threading
from collections import deque
from tools.bridge_writer import Spool
from tools.bridge_manifest import complete

def capture(path,source,capacity,expected_count):
    if not isinstance(capacity,int) or not 1<=capacity<=256*1024*1024 or not isinstance(expected_count,int) or not 1<=expected_count<=100000:
        raise ValueError("invalid capture limits")
    cv=threading.Condition()
    queue=deque()
    used=peak=count=total=0
    done=False
    errors=[]
    digest=hashlib.sha256()
    spool=Spool(path)
    def writer():
        nonlocal used
        try:
            while True:
                with cv:
                    cv.wait_for(lambda:queue or done or errors)
                    if errors or not queue:
                        return
                    i,data=queue.popleft()
                spool.append(i,data)
                with cv:
                    used-=len(data)
                    cv.notify_all()
        except BaseException as exc:
            with cv:
                errors.append(exc)
                cv.notify_all()
    thread=threading.Thread(target=writer)
    thread.start()
    try:
        try:
            for data in source:
                with cv:
                    if errors:
                        break
                    if count>=expected_count or not isinstance(data,bytes) or not 1<=len(data)<=16*1024*1024 or used+len(data)>capacity:
                        raise ValueError("invalid frame or capture overflow")
                    queue.append((count,data))
                    used+=len(data)
                    peak=max(peak,used)
                    count+=1
                    total+=len(data)
                    digest.update(data)
                    cv.notify()
        except BaseException as exc:
            with cv:
                errors.append(exc)
        finally:
            with cv:
                done=True
                cv.notify_all()
            thread.join()
    finally:
        spool.close()
    if errors:
        raise errors[0]
    if count!=expected_count:
        raise ValueError("unexpected capture frame count")
    result=complete(path,{"frames":count,"payload_bytes":total,"sha256":digest.hexdigest()})
    return {**result,"peak_buffer_bytes":peak}
