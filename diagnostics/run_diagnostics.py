
from collectors.system_monitor import SystemMonitor
from diagnostics.rule_engine import RuleEngine
from diagnostics.health_score import HealthScore


def main():

    print("=" * 65)
    print("        FIXMATE AI - INTELLIGENT DIAGNOSTICS")
    print("=" * 65)

    print("\nScanning your system...\n")

    monitor = SystemMonitor()
    metrics = monitor.get_all_metrics()

    engine = RuleEngine()
    results = engine.analyze(metrics)

    scorer = HealthScore()
    score = scorer.calculate(results)
    status = scorer.get_status(score)

    for result in results:

        print("-" * 65)

        print(
            f"[{result['severity']}] "
            f"{result['component']}"
        )

        print(f"Issue: {result['issue']}")
        print(f"Evidence: {result['evidence']}")

        print(
            f"Recommendation: "
            f"{result['recommendation']}"
        )

    print("\n" + "=" * 65)
    print("SYSTEM DIAGNOSTIC SUMMARY")
    print("=" * 65)

    if score is None:
        print("System Condition Score: Unavailable")
    else:
        print(f"System Condition Score: {score}/100")

    print(f"Overall Status: {status}")

    for severity in [
        "NORMAL", "WARNING", "CRITICAL", "UNKNOWN"
    ]:

        count = sum(
            result["severity"] == severity
            for result in results
        )

        print(f"{severity}: {count}")

    print("=" * 65)
    print("Diagnostic scan completed successfully!")


if __name__ == "__main__":
    main()
