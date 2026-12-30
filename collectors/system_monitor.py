
import psutil
import platform
import os
from datetime import datetime


class SystemMonitor:

    def get_system_info(self):
        return {
            "os": platform.system(),
            "os_version": platform.version(),
            "processor": platform.processor(),
            "architecture": platform.machine(),
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True)
        }

    def get_cpu_info(self):
        frequency = psutil.cpu_freq()

        return {
            "usage_percent": psutil.cpu_percent(interval=1),
            "frequency_mhz": round(frequency.current, 2)
            if frequency else None
        }

    def get_memory_info(self):
        memory = psutil.virtual_memory()

        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "usage_percent": memory.percent
        }

    def get_disk_info(self):
        system_drive = os.environ.get("SystemDrive", "C:") + "\\"
        disk = psutil.disk_usage(system_drive)

        return {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "usage_percent": disk.percent
        }

    def get_battery_info(self):
        battery = psutil.sensors_battery()

        if battery is None:
            return {"status": "Unavailable"}

        return {
            "percentage": battery.percent,
            "charging": battery.power_plugged
        }

    def get_network_info(self):
        network = psutil.net_io_counters()

        return {
            "sent_mb": round(network.bytes_sent / (1024 ** 2), 2),
            "received_mb": round(network.bytes_recv / (1024 ** 2), 2)
        }

    def get_process_info(self):
        return {
            "total_processes": len(psutil.pids())
        }

    def get_all_metrics(self):
        return {
            "timestamp": datetime.now().isoformat(),
            "system": self.get_system_info(),
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "disk": self.get_disk_info(),
            "battery": self.get_battery_info(),
            "network": self.get_network_info(),
            "processes": self.get_process_info()
        }
