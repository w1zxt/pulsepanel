import time
from collections import deque
from threading import Lock

import psutil


class Monitor:
    def __init__(self, limit=120):
        self.history = deque(maxlen=limit)
        self.lock = Lock()
        self.previous = None
        psutil.cpu_percent()

    def sample(self):
        with self.lock:
            now = time.time()
            net = psutil.net_io_counters()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            sent = received = 0
            if self.previous:
                t, old_sent, old_received = self.previous
                elapsed = max(now - t, 0.001)
                sent = max(0, net.bytes_sent - old_sent) / elapsed
                received = max(0, net.bytes_recv - old_received) / elapsed
            self.previous = now, net.bytes_sent, net.bytes_recv
            item = dict(time=now, cpu=psutil.cpu_percent(), memory=memory.percent,
                        disk=disk.percent, sent=round(sent), received=round(received))
            self.history.append(item)
            return list(self.history)
