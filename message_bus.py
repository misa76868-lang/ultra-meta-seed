"""
message_bus.py - Message Bus مینیمال و مستقل
"""

import threading
import queue
import time
import uuid
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional


class EventType(Enum):
    """انواع رویدادهای ساده"""
    SYSTEM_START = "system_start"
    SYSTEM_STOP = "system_stop"
    MODULE_LOADED = "module_loaded"
    HEALTH_CHECK = "health_check"
    ERROR = "error"
    CUSTOM = "custom"


@dataclass
class Event:
    """ساختار رویداد ساده"""
    event_type: EventType
    source: str = "system"
    data: Any = None
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __str__(self):
        return f"[{self.timestamp.strftime('%H:%M:%S')}] {self.source} -> {self.event_type.value}: {self.data}"


class SimpleMessageBus:
    """Message Bus ساده با قابلیت‌های اصلی"""
    
    def __init__(self, name="MainBus"):
        self.name = name
        self.running = False
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.event_queue = queue.Queue(maxsize=1000)
        self.worker_thread: Optional[threading.Thread] = None
        self.stats = {
            "events_published": 0,
            "events_delivered": 0,
            "events_failed": 0
        }
        
    def start(self):
        """شروع Message Bus"""
        if self.running:
            return
        
        print(f"🚀 [{self.name}] Starting...")
        self.running = True
        
        self.worker_thread = threading.Thread(
            target=self._worker_loop,
            name=f"{self.name}_Worker",
            daemon=True
        )
        self.worker_thread.start()
        
        self.publish(Event(
            event_type=EventType.SYSTEM_START,
            source="message_bus",
            data={"name": self.name, "timestamp": datetime.now().isoformat()}
        ))
        
        print(f"✅ [{self.name}] Started successfully")
    
    def stop(self):
        """توقف Message Bus"""
        if not self.running:
            return
        
        print(f"🛑 [{self.name}] Stopping...")
        self.running = False
        
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2.0)
        
        self.publish(Event(
            event_type=EventType.SYSTEM_STOP,
            source="message_bus",
            data={"name": self.name}
        ))
        
        print(f"✅ [{self.name}] Stopped")
    
    def subscribe(self, event_type: EventType, callback: Callable[[Event], None]):
        """عضویت برای دریافت رویداد"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        
        if callback not in self.subscribers[event_type]:
            self.subscribers[event_type].append(callback)
    
    def publish(self, event: Event) -> str:
        """انتشار رویداد"""
        if not self.running:
            print(f"⚠️ [{self.name}] Bus is not running. Event queued.")
        
        try:
            self.event_queue.put(event, block=False)
            self.stats["events_published"] += 1
            return event.event_id
        except queue.Full:
            print(f"❌ [{self.name}] Event queue is full!")
            self.stats["events_failed"] += 1
            return ""
    
    def _worker_loop(self):
        """حلقه worker برای پردازش رویدادها"""
        print(f"🔄 [{self.name}] Worker started")
        
        while self.running or not self.event_queue.empty():
            try:
                event = self.event_queue.get(timeout=0.5)
                
                if event.event_type in self.subscribers:
                    for callback in self.subscribers[event.event_type]:
                        try:
                            callback(event)
                            self.stats["events_delivered"] += 1
                        except Exception as e:
                            print(f"❌ [{self.name}] Callback error: {e}")
                            self.stats["events_failed"] += 1
                
                self.event_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ [{self.name}] Worker error: {e}")
        
        print(f"🔄 [{self.name}] Worker stopped")
    
    def get_stats(self) -> Dict:
        """دریافت آمار"""
        return {
            **self.stats,
            "queue_size": self.event_queue.qsize(),
            "running": self.running,
            "subscriber_count": sum(len(callbacks) for callbacks in self.subscribers.values())
        }
    
    def health_check(self) -> Dict:
        """بررسی سلامت"""
        return {
            "status": "healthy" if self.running else "stopped",
            "uptime": "N/A",
            "queue_health": "good" if self.event_queue.qsize() < 100 else "congested",
            "worker_alive": self.worker_thread.is_alive() if self.worker_thread else False
        }


# Empty __init__ for package
