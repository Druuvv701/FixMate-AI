
class RuleEngine:

    def create_result(
        self, component, severity,
        issue, evidence, recommendation
    ):
        return {
            "component": component,
            "severity": severity,
            "issue": issue,
            "evidence": evidence,
            "recommendation": recommendation
        }

    def check_cpu(self, metrics):

        usage = metrics["cpu"]["usage_percent"]

        if usage >= 95:
            severity = "CRITICAL"
            issue = "Very high CPU utilization"
            recommendation = (
                "Check Task Manager for resource-intensive "
                "applications. Verify whether rendering or "
                "another expected workload is running."
            )

        elif usage >= 80:
            severity = "WARNING"
            issue = "High CPU utilization"
            recommendation = (
                "Review active applications and monitor "
                "whether CPU usage remains high."
            )

        else:
            severity = "NORMAL"
            issue = "CPU utilization within threshold"
            recommendation = "No immediate action required."

        return self.create_result(
            "CPU",
            severity,
            issue,
            f"CPU usage: {usage}%",
            recommendation
        )

    def check_memory(self, metrics):

        usage = metrics["memory"]["usage_percent"]
        available = metrics["memory"]["available_gb"]

        if usage >= 95:
            severity = "CRITICAL"
            issue = "Very high memory utilization"
            recommendation = (
                "Save your work and close unnecessary "
                "memory-intensive applications."
            )

        elif usage >= 80:
            severity = "WARNING"
            issue = "High memory utilization"
            recommendation = (
                "Review memory-intensive applications "
                "and unused browser tabs."
            )

        else:
            severity = "NORMAL"
            issue = "Memory utilization within threshold"
            recommendation = "No immediate action required."

        return self.create_result(
            "Memory",
            severity,
            issue,
            f"RAM usage: {usage}% | "
            f"Available: {available} GB",
            recommendation
        )

    def check_storage(self, metrics):

        usage = metrics["disk"]["usage_percent"]
        free = metrics["disk"]["free_gb"]

        if usage >= 95:
            severity = "CRITICAL"
            issue = "Very low storage space"
            recommendation = (
                "Review large files and unused applications. "
                "Back up important files before cleanup."
            )

        elif usage >= 85:
            severity = "WARNING"
            issue = "Low available storage"
            recommendation = (
                "Review downloads, temporary files "
                "and unused applications."
            )

        else:
            severity = "NORMAL"
            issue = "Storage utilization within threshold"
            recommendation = "No immediate action required."

        return self.create_result(
            "Storage",
            severity,
            issue,
            f"Storage usage: {usage}% | Free: {free} GB",
            recommendation
        )

    def check_battery(self, metrics):

        battery = metrics["battery"]
        percentage = battery.get("percentage")
        plugged = battery.get("charging")

        if percentage is None or plugged is None:
            return self.create_result(
                "Battery",
                "UNKNOWN",
                "Battery information unavailable",
                "Required battery readings unavailable",
                "Check battery information in Windows."
            )

        if percentage <= 10 and not plugged:
            severity = "CRITICAL"
            issue = "Very low battery charge"
            recommendation = (
                "Save your work and connect the charger."
            )

        elif percentage <= 20 and not plugged:
            severity = "WARNING"
            issue = "Low battery charge"
            recommendation = "Connect the charger soon."

        else:
            severity = "NORMAL"
            issue = "Battery charge within threshold"
            recommendation = "No immediate action required."

        return self.create_result(
            "Battery",
            severity,
            issue,
            f"Charge: {percentage}% | Plugged in: {plugged}",
            recommendation
        )

    def analyze(self, metrics):

        return [
            self.check_cpu(metrics),
            self.check_memory(metrics),
            self.check_storage(metrics),
            self.check_battery(metrics)
        ]
