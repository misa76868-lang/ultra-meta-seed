#!/usr/bin/env python3
"""
demo.py - اسکریپت نمایش عملکرد سیستم مینیمال
"""

import time
import random
import threading
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.message_bus import SimpleMessageBus, Event, EventType
from core.silent_guardian import init_guardian


class DemoModule:
    """ماژول نمایشی برای شبیه‌سازی یک ماژول سیستم"""
    
    def __init__(self, name: str, bus: SimpleMessageBus):
        self.name = name
        self.bus = bus
        self.message_count = 0
        
        self.bus.subscribe(EventType.CUSTOM, self.handle_custom_event)
        self.bus.subscribe(EventType.HEALTH_CHECK, self.handle_health_check)
        
        self.bus.publish(Event(
            event_type=EventType.MODULE_LOADED,
            source=self.name,
            data={"version": "1.0.0", "timestamp": datetime.now().isoformat()}
        ))
        
        print(f"[+] Module '{name}' loaded and subscribed to bus")
    
    def handle_custom_event(self, event: Event):
        """مدیریت رویدادهای سفارشی"""
        self.message_count += 1
        print(f"  [{self.name}] Received custom event #{self.message_count}: {event.data}")
    
    def handle_health_check(self, event: Event):
        """مدیریت رویدادهای سلامت"""
        print(f"  [{self.name}] Health check received: {event.data}")
    
    def send_message(self, content: str):
        """ارسال پیام"""
        event = Event(
            event_type=EventType.CUSTOM,
            source=self.name,
            data={
                "message": content,
                "count": self.message_count,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        event_id = self.bus.publish(event)
        if event_id:
            print(f"  [{self.name}] Sent message: '{content}' (ID: {event_id[:8]}...)")
        else:
            print(f"  [{self.name}] Failed to send message")
        
        return event_id


def simulate_bus_failure(bus: SimpleMessageBus, delay: int = 8):
    """شبیه‌سازی سقوط Bus"""
    time.sleep(delay)
    print("\n[!] SIMULATING BUS FAILURE!")
    bus.stop()


def run_demo():
    """اجرای دموی اصلی"""
    print("=" * 60)
    print("ULTRA META SYSTEM - MINIMAL SEED DEMO")
    print("=" * 60)
    
    # راه‌اندازی
    main_bus = SimpleMessageBus("MainBus")
    main_bus.start()
    
    guardian = init_guardian(main_bus)
    guardian.start_monitoring()
    
    modules = [
        DemoModule("Analytics", main_bus),
        DemoModule("Monitor", main_bus)
    ]
    
    # ترافیک عادی
    print("\nSimulating normal traffic...")
    for i in range(5):
        random.choice(modules).send_message(f"msg-{i}")
        time.sleep(0.5)
    
    # شروع شبیه‌سازی سقوط
    threading.Thread(target=simulate_bus_failure, args=(main_bus,), daemon=True).start()
    
    # ترافیک پس از سقوط
    print("\nContinuing traffic post-failure...\n")
    time.sleep(12)
    
    for i in range(3):
        random.choice(modules).send_message(f"post-fail-{i}")
        time.sleep(1)
    
    # وضعیت نهایی
    print("\n" + "=" * 60)
    print("FINAL STATUS")
    print("=" * 60)
    
    print(f"Main Bus: {'RUNNING' if main_bus.running else 'STOPPED'}")
    status = guardian.get_status()
    print(f"Guardian State: {status['state'].upper()}")
    print(f"Backup Bus: {'RUNNING' if status['backup_bus_running'] else 'STOPPED'}")
    
    print(f"\nStats: {status['stats']}")
    
    # پاکسازی
    guardian.stop_monitoring()
    if status['backup_bus_running'] and guardian.backup_bus:
        guardian.backup_bus.stop()
    if main_bus.running:
        main_bus.stop()
    
    print("\n[+] DEMO COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n[!] Demo interrupted by user")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()