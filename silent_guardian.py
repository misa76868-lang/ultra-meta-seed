"""
silent_guardian.py - SilentGuardian با قابلیت راه‌اندازی Bus جایگزین
"""

import threading
import time
from enum import Enum
from typing import Dict, Any, Optional
from datetime import datetime

from .message_bus import SimpleMessageBus, Event, EventType


class CircuitState(Enum):
    """حالت‌های مدارشکن"""
    CLOSED = "closed"      # حالت عادی
    OPEN = "open"          # Bus اصلی سقط کرده
    HALF_OPEN = "half_open" # در حال آزمایش


class SilentGuardian:
    """
    SilentGuardian - مدارشکن هوشمند
    - نظارت بر سلامت Bus اصلی
    - راه‌اندازی Bus جایگزین هنگام سقوط
    - بازیابی خودکار
    """
    
    def __init__(self, main_bus: SimpleMessageBus):
        self.main_bus = main_bus
        self.state = CircuitState.CLOSED
        self.backup_bus: Optional[SimpleMessageBus] = None
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        self.failure_threshold = 3
        self.consecutive_failures = 0
        self.health_check_interval = 2
        
        self.stats = {
            "health_checks": 0,
            "failures_detected": 0,
            "failovers_triggered": 0,
            "recoveries": 0
        }
        
        print(f"🛡️ SilentGuardian initialized for {main_bus.name}")
    
    def start_monitoring(self):
        """شروع نظارت بر Bus اصلی"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitoring_loop,
            name="SilentGuardian_Monitor",
            daemon=True
        )
        self.monitor_thread.start()
        
        print("🔍 SilentGuardian monitoring started")
    
    def stop_monitoring(self):
        """توقف نظارت"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
        
        if self.backup_bus and self.backup_bus.running:
            self.backup_bus.stop()
        
        print("🛑 SilentGuardian monitoring stopped")
    
    def _monitoring_loop(self):
        """حلقه نظارت بر سلامت Bus"""
        print("🔄 SilentGuardian monitor loop started")
        
        while self.monitoring:
            try:
                is_healthy = self._check_bus_health()
                self.stats["health_checks"] += 1
                
                if is_healthy:
                    self.consecutive_failures = 0
                    
                    if self.state == CircuitState.OPEN:
                        print("🎉 Main Bus recovered! Transitioning to HALF_OPEN")
                        self.state = CircuitState.HALF_OPEN
                        self._test_main_bus_recovery()
                
                else:
                    self.consecutive_failures += 1
                    self.stats["failures_detected"] += 1
                    
                    print(f"⚠️ Bus health check failed ({self.consecutive_failures}/{self.failure_threshold})")
                    
                    if (self.consecutive_failures >= self.failure_threshold and 
                        self.state != CircuitState.OPEN):
                        self._trigger_failover()
                
                time.sleep(self.health_check_interval)
                
            except Exception as e:
                print(f"❌ Monitoring error: {e}")
                time.sleep(5)
        
        print("🔄 SilentGuardian monitor loop stopped")
    
    def _check_bus_health(self) -> bool:
        """بررسی سلامت Bus اصلی"""
        try:
            if not self.main_bus.running:
                return False
            
            health_event = Event(
                event_type=EventType.HEALTH_CHECK,
                source="silent_guardian",
                data={"check_id": int(time.time())}
            )
            
            event_id = self.main_bus.publish(health_event)  # FIXED: was main_ship
            return bool(event_id)
            
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False
    
    def _trigger_failover(self):
        """فعال‌سازی راه جایگزین"""
        print("🚨🚨🚨 FAILOVER TRIGGERED! Main Bus is down!")
        self.state = CircuitState.OPEN
        self.stats["failovers_triggered"] += 1
        
        self._start_backup_bus()
        self._notify_system_of_failover()
        self._start_recovery_attempts()
    
    def _start_backup_bus(self):
        """راه‌اندازی Bus جایگزین"""
        print("🔄 Starting Backup Bus...")
        
        self.backup_bus = SimpleMessageBus("BackupBus")
        self._replicate_subscribers()
        self.backup_bus.start()
        
        print("✅ Backup Bus started successfully")
        
        self.backup_bus.publish(Event(
            event_type=EventType.SYSTEM_START,
            source="silent_guardian",
            data={
                "message": "Backup Bus activated due to main bus failure",
                "timestamp": datetime.now().isoformat()
            }
        ))
    
    def _replicate_subscribers(self):
        """کپی کردن subscribers از Bus اصلی به Bus جایگزین"""
        if not self.backup_bus:
            return
        
        def backup_event_handler(event: Event):
            print(f"📦 [BackupBus] Processing: {event}")
        
        self.backup_bus.subscribe(EventType.HEALTH_CHECK, backup_event_handler)
        self.backup_bus.subscribe(EventType.CUSTOM, backup_event_handler)
    
    def _notify_system_of_failover(self):
        """اطلاع‌رسانی به سیستم"""
        print("📢 Notifying system of failover activation")
        
        try:
            with open("/tmp/ultra_failover_active", "w") as f:
                f.write(datetime.now().isoformat())
        except:
            pass
        
        if self.backup_bus:
            self.backup_bus.publish(Event(
                event_type=EventType.CUSTOM,
                source="silent_guardian",
                data={
                    "type": "failover_activated",
                    "message": "System is running on backup bus",
                    "timestamp": datetime.now().isoformat()
                }
            ))
    
    def _start_recovery_attempts(self):
        """شروع تلاش‌های بازیابی Bus اصلی"""
        print("🔧 Starting recovery attempts for Main Bus...")
        
        recovery_thread = threading.Thread(
            target=self._recovery_loop,
            name="RecoveryAttempts",
            daemon=True
        )
        recovery_thread.start()
    
    def _recovery_loop(self):
        """حلقه تلاش برای بازیابی Bus اصلی"""
        attempt = 0
        max_attempts = 10
        
        while (self.state == CircuitState.OPEN and 
               attempt < max_attempts and 
               self.monitoring):
            
            attempt += 1
            print(f"🔄 Recovery attempt {attempt}/{max_attempts}")
            
            try:
                if not self.main_bus.running:
                    print("🔄 Attempting to restart Main Bus...")
                    self.main_bus.start()
                
                if self._check_bus_health():
                    print("✅ Main Bus recovered successfully!")
                    self.state = CircuitState.HALF_OPEN
                    self.stats["recoveries"] += 1
                    self._test_main_bus_recovery()
                    break
                
            except Exception as e:
                print(f"❌ Recovery attempt {attempt} failed: {e}")
            
            time.sleep(5)
        
        if attempt >= max_attempts:
            print("💀 Maximum recovery attempts reached. Staying on Backup Bus.")
    
    def _test_main_bus_recovery(self):
        """آزمایش بازیابی Bus اصلی"""
        print("🧪 Testing Main Bus recovery...")
        
        test_events = [
            Event(EventType.CUSTOM, "silent_guardian", {"test": "recovery", "phase": 1}),
            Event(EventType.CUSTOM, "silent_guardian", {"test": "recovery", "phase": 2}),
            Event(EventType.HEALTH_CHECK, "silent_guardian", {"test": True}),
        ]
        
        success_count = 0
        
        for event in test_events:
            try:
                event_id = self.main_bus.publish(event)
                if event_id:
                    success_count += 1
                    print(f"  ✓ Test event published: {event_id[:8]}...")
                else:
                    print(f"  ✗ Failed to publish test event")
            except Exception as e:
                print(f"  ✗ Error publishing test event: {e}")
        
        if success_count == len(test_events):
            print("✅ Main Bus recovery test PASSED")
            self.state = CircuitState.CLOSED
            
            if self.backup_bus and self.backup_bus.running:
                print("🛑 Stopping Backup Bus...")
                self.backup_bus.stop()
                self.backup_bus = None
            
            print("🎊 System fully recovered to Main Bus!")
        else:
            print("❌ Main Bus recovery test FAILED")
            self.state = CircuitState.OPEN
    
    def get_status(self) -> Dict[str, Any]:
        """دریافت وضعیت کامل"""
        return {
            "state": self.state.value,
            "monitoring": self.monitoring,
            "main_bus_running": self.main_bus.running if self.main_bus else False,
            "backup_bus_running": self.backup_bus.running if self.backup_bus else False,
            "consecutive_failures": self.consecutive_failures,
            "stats": self.stats.copy(),
            "health_check_interval": self.health_check_interval
        }


def init_guardian(main_bus: SimpleMessageBus) -> SilentGuardian:
    """مقداردهی اولیه SilentGuardian"""
    return SilentGuardian(main_bus)
