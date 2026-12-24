"""Smart consecutive-failure alert and recovery tracking for PySentinel."""

from datetime import datetime


class AlertManager:
    """Track consecutive check failures and emit ALERT / RECOVERED events."""

    def __init__(self, log_path=None, threshold=2):
        if threshold < 1:
            raise ValueError("Alert threshold must be at least 1.")
        self.log_path = log_path
        self.threshold = threshold
        self.failure_counts = {}
        self.active_alerts = set()

    def _write_log(self, timestamp, message):
        """Append an alert or recovery line to alerts.log when configured."""
        if not self.log_path:
            return
        with open(self.log_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"[{timestamp}] {message}\n")

    def process_results(self, results, timestamp=None):
        """Evaluate check results and return triggered ALERT / RECOVERED events."""
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        events = []
        for item in results:
            if not isinstance(item, dict):
                continue

            name = item.get("name", "Unknown Check")
            status = item.get("status", "FAIL")

            if status == "FAIL":
                count = self.failure_counts.get(name, 0) + 1
                self.failure_counts[name] = count

                if count >= self.threshold and name not in self.active_alerts:
                    self.active_alerts.add(name)
                    message = f"[ALERT] {name} failed {count} consecutive times."
                    self._write_log(timestamp, message)
                    events.append(
                        {
                            "type": "ALERT",
                            "name": name,
                            "count": count,
                            "message": message,
                        }
                    )
            elif status == "OK":
                if name in self.active_alerts:
                    self.active_alerts.discard(name)
                    message = f"[RECOVERED] {name} is working again."
                    self._write_log(timestamp, message)
                    events.append(
                        {
                            "type": "RECOVERED",
                            "name": name,
                            "message": message,
                        }
                    )
                self.failure_counts[name] = 0
            else:
                # Non-FAIL statuses like WARN break a consecutive failure streak.
                self.failure_counts[name] = 0

        return events
