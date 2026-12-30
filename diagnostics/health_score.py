
class HealthScore:

    WEIGHTS = {
        "CPU": 30,
        "Memory": 25,
        "Storage": 30,
        "Battery": 15
    }

    PENALTIES = {
        "NORMAL": 0,
        "WARNING": 0.5,
        "CRITICAL": 1.0
    }

    def calculate(self, results):

        total_weight = 0
        total_penalty = 0

        for result in results:

            component = result["component"]
            severity = result["severity"]

            if severity not in self.PENALTIES:
                continue

            weight = self.WEIGHTS.get(component, 0)

            total_weight += weight

            total_penalty += (
                weight * self.PENALTIES[severity]
            )

        if total_weight == 0:
            return None

        score = 100 * (
            1 - total_penalty / total_weight
        )

        return round(max(0, min(100, score)), 2)

    def get_status(self, score):

        if score is None:
            return "UNAVAILABLE"

        if score >= 90:
            return "GOOD"

        elif score >= 70:
            return "NEEDS ATTENTION"

        elif score >= 50:
            return "POOR"

        else:
            return "CRITICAL"
