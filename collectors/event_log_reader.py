
import json
import subprocess


class EventLogReader:

    def get_recent_events(self):

        command = r"""
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8

        try {
            $events = Get-WinEvent -FilterHashtable @{
                LogName = @('System', 'Application')
                Level = @(1, 2, 3)
                StartTime = (Get-Date).AddDays(-7)
            } -MaxEvents 50 -ErrorAction Stop
        }
        catch {
            if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {
                $events = @()
            }
            else {
                throw
            }
        }

        $results = @(
            $events | ForEach-Object {
                [PSCustomObject]@{
                    timestamp = $_.TimeCreated.ToString('o')
                    event_id = $_.Id
                    level = $_.Level
                    severity = $_.LevelDisplayName
                    source = $_.ProviderName
                    log_name = $_.LogName
                }
            }
        )

        ConvertTo-Json -InputObject $results -Depth 3 -Compress
        """

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip()
                or "Unable to retrieve Windows event logs."
            )

        events = json.loads(result.stdout)

        severity_map = {
            1: "CRITICAL",
            2: "ERROR",
            3: "WARNING"
        }

        for event in events:
            event["severity"] = severity_map.get(
                event["level"], "UNKNOWN"
            )

        return events

    def get_summary(self):

        events = self.get_recent_events()

        return {
            "total_events": len(events),
            "critical": sum(
                e["severity"] == "CRITICAL" for e in events
            ),
            "errors": sum(
                e["severity"] == "ERROR" for e in events
            ),
            "warnings": sum(
                e["severity"] == "WARNING" for e in events
            ),
            "events": events
        }


if __name__ == "__main__":

    reader = EventLogReader()

    try:
        summary = reader.get_summary()

        print("=" * 60)
        print("FIXMATE AI - WINDOWS EVENT LOG ANALYSIS")
        print("=" * 60)

        print(f"Events retrieved: {summary['total_events']}")
        print(f"Critical: {summary['critical']}")
        print(f"Errors: {summary['errors']}")
        print(f"Warnings: {summary['warnings']}")

        print("\nRECENT WINDOWS EVENTS\n")

        for event in summary["events"][:10]:
            print("-" * 60)
            print("Severity:", event["severity"])
            print("Event ID:", event["event_id"])
            print("Source:", event["source"])
            print("Log:", event["log_name"])
            print("Time:", event["timestamp"])

    except Exception as error:
        print(f"Event log collection failed: {error}")
