
import json
from collectors.system_monitor import SystemMonitor


def main():
    print("=" * 55)
    print("             FIXMATE AI v0.1.0")
    print("         Detect. Diagnose. Resolve.")
    print("=" * 55)

    monitor = SystemMonitor()

    print("\nCollecting system information...\n")

    metrics = monitor.get_all_metrics()

    print(json.dumps(metrics, indent=4))

    print("\n" + "=" * 55)
    print("System scan completed successfully!")
    print("=" * 55)


if __name__ == "__main__":
    main()
