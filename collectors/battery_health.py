
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import json

from pathlib import Path
from datetime import datetime

import psutil


class BatteryHealthMonitor:

    def get_battery_health(self):

        battery = psutil.sensors_battery()

        result = {
            "available": battery is not None,

            "charge_percentage":
                battery.percent if battery else None,

            "power_plugged":
                battery.power_plugged if battery else None,

            "battery_name": None,
            "manufacturer": None,
            "chemistry": None,
            "design_capacity_mwh": None,
            "full_charge_capacity_mwh": None,
            "capacity_lost_mwh": None,
            "health_percentage": None,
            "degradation_percentage": None,
            "cycle_count": None,
            "battery_count": 0,
            "timestamp": datetime.now().isoformat(),
            "status": "Capacity information unavailable"
        }

        if battery is None:

            result["status"] = "No battery detected"

            return result


        # GENERATE WINDOWS BATTERY REPORT

        with tempfile.TemporaryDirectory() as folder:

            report_path = Path(folder) / "battery_report.xml"

            process = subprocess.run(
                [
                    "powercfg",
                    "/batteryreport",
                    "/xml",
                    "/output",
                    str(report_path)
                ],
                capture_output=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            if (
                process.returncode != 0
                or not report_path.exists()
            ):

                result["status"] = (
                    "Windows battery report generation failed"
                )

                return result


            # PARSE XML REPORT

            root = ET.parse(report_path).getroot()


            def local_name(tag):

                return tag.split("}")[-1]


            def get_value(element, name):

                for child in element:

                    if local_name(child.tag) == name:

                        return (
                            child.text.strip()
                            if child.text else None
                        )

                return None


            def get_number(element, name):

                value = get_value(element, name)

                try:

                    number = int(value.replace(",", ""))

                    return number if number >= 0 else None

                except (
                    ValueError,
                    TypeError,
                    AttributeError
                ):

                    return None


            # SUPPORT DIFFERENT WINDOWS XML STRUCTURES

            battery_container = next(
                (
                    element for element in root.iter()
                    if local_name(element.tag)
                    in ("Batteries", "InstalledBatteries")
                    and any(
                        local_name(child.tag) == "Battery"
                        for child in element
                    )
                ),
                None
            )

            if battery_container is None:

                result["status"] = (
                    "Battery section not found in XML report"
                )

                return result


            batteries = [
                element for element in battery_container
                if local_name(element.tag) == "Battery"
            ]


            result["battery_count"] = len(batteries)


            if not batteries:

                result["status"] = (
                    "No battery records found"
                )

                return result


            # BATTERY INFORMATION

            if len(batteries) == 1:

                primary = batteries[0]

                result["battery_name"] = (
                    get_value(primary, "Id")
                    or get_value(primary, "Name")
                )

                result["manufacturer"] = get_value(
                    primary, "Manufacturer"
                )

                result["chemistry"] = get_value(
                    primary, "Chemistry"
                )

                result["cycle_count"] = get_number(
                    primary, "CycleCount"
                )


            # BATTERY CAPACITY

            design_values = [
                get_number(battery, "DesignCapacity")
                for battery in batteries
            ]

            full_values = [
                get_number(battery, "FullChargeCapacity")
                for battery in batteries
            ]


            if not all(
                value is not None and value > 0
                for value in design_values
            ):

                result["status"] = (
                    "Design capacity unavailable"
                )

                return result


            if not all(
                value is not None and value > 0
                for value in full_values
            ):

                result["status"] = (
                    "Full charge capacity unavailable"
                )

                return result


            design_capacity = sum(design_values)

            full_capacity = sum(full_values)


            # BATTERY HEALTH CALCULATIONS

            health = (
                full_capacity / design_capacity
            ) * 100


            degradation = max(0, 100 - health)


            capacity_lost = max(
                0,
                design_capacity - full_capacity
            )


            result["design_capacity_mwh"] = (
                design_capacity
            )

            result["full_charge_capacity_mwh"] = (
                full_capacity
            )

            result["capacity_lost_mwh"] = (
                capacity_lost
            )

            result["health_percentage"] = round(
                health, 2
            )

            result["degradation_percentage"] = round(
                degradation, 2
            )

            result["status"] = (
                "Capacity measurements available"
            )


        return result


if __name__ == "__main__":

    monitor = BatteryHealthMonitor()

    try:

        result = monitor.get_battery_health()

        print("=" * 60)
        print("FIXMATE AI - BATTERY HEALTH ANALYSIS")
        print("=" * 60)

        print(json.dumps(result, indent=4))

        print("=" * 60)

        print("Battery analysis completed.")

    except Exception as error:

        print(f"Battery health analysis failed: {error}")
