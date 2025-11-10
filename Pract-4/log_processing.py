

import os
import re
from datetime import datetime
import time

# --- ANSI color codes ---
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"

# --- Log sources (simulated) ---
LOG_SOURCES = {
    'system': 'sys.log',
    'auth': 'auth.log',
    'app': 'app.log'
}

# --- Event patterns ---
EVENT_PATTERNS = {
    'failed_login': r'Failed (password|login attempt)',
    'system_error': r'\[ERROR\]',
    'app_crash': r'Application crashed',
    'high_cpu': r'CPU usage detected: \d{2,3}%',
    'disk_space_low': r'Disk space low|Disk usage exceeds \d{2,3}%'
}


class LogCapture:
    def __init__(self, log_dir='captured_logs'):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

    def capture_logs(self):
        print(f"{CYAN}{BOLD}🗂️  Capturing Logs...{RESET}")
        for source, path in LOG_SOURCES.items():
            captured_log = os.path.join(self.log_dir, f'{source}_log.txt')
            with open(captured_log, 'w') as f:
                f.write(self.simulate_log_content(source))
            print(f"  ✅ Captured {source.capitalize()} logs → {captured_log}")
        print(f"{GREEN}✔ All logs captured successfully.{RESET}\n")

    def simulate_log_content(self, source):
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if source == 'system':
            return f"{current_time} [INFO] System started\n{current_time} [ERROR] Disk space low\n"
        elif source == 'auth':
            return f"{current_time} [INFO] User login successful\n{current_time} [WARN] Failed login attempt\n"
        elif source == 'app':
            return f"{current_time} [INFO] Application started\n{current_time} [ERROR] Application crashed\n"


class EventCorrelator:
    def __init__(self, log_dir):
        self.log_dir = log_dir

    def correlate_events(self):
        print(f"{MAGENTA}{BOLD}🔍 Correlating Events...{RESET}")
        all_events = []
        for source, path in LOG_SOURCES.items():
            captured_log = os.path.join(self.log_dir, f'{source}_log.txt')
            with open(captured_log, 'r') as f:
                content = f.read()
                for event_type, pattern in EVENT_PATTERNS.items():
                    matches = re.finditer(pattern, content)
                    for match in matches:
                        all_events.append({
                            'timestamp': self.extract_timestamp(content[:match.start()]),
                            'source': source,
                            'event_type': event_type,
                            'message': match.group()
                        })

        all_events.sort(key=lambda x: x['timestamp'])
        correlated_events = self.find_correlated_events(all_events)

        print(f"{GREEN}✔ Event correlation completed.{RESET}\n")
        return correlated_events

    def extract_timestamp(self, text):
        matches = re.findall(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', text)
        return matches[-1] if matches else datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def find_correlated_events(self, events, time_window=5):
        correlated = []
        for i, event in enumerate(events):
            related = [event]
            for other_event in events[i + 1:]:
                if (datetime.strptime(other_event['timestamp'], '%Y-%m-%d %H:%M:%S') -
                        datetime.strptime(event['timestamp'], '%Y-%m-%d %H:%M:%S')).seconds <= time_window:
                    related.append(other_event)
                else:
                    break
            if len(related) > 1:
                correlated.append(related)
        return correlated


def main():
    print(f"{BOLD}{BLUE}=============================================={RESET}")
    print(f"{BOLD}{YELLOW}         🧠 LOG CAPTURE AND CORRELATION SYSTEM{RESET}")
    print(f"{BOLD}{BLUE}=============================================={RESET}\n")

    log_capture = LogCapture()
    log_capture.capture_logs()

    time.sleep(1)  # simulate delay

    event_correlator = EventCorrelator(log_capture.log_dir)
    correlated_events = event_correlator.correlate_events()

    # --- Print correlated events beautifully ---
    print(f"{BOLD}{YELLOW}📊 CORRELATED EVENTS (within 5 seconds){RESET}")
    print(f"{BLUE}----------------------------------------------{RESET}")

    if not correlated_events:
        print(f"{RED}❌ No correlated events found.{RESET}")
    else:
        for i, event_group in enumerate(correlated_events, start=1):
            print(f"\n{MAGENTA}🧩 Event Group #{i}{RESET}")
            print(f"{'-'*50}")
            for event in event_group:
                color = (
                    RED if "error" in event['event_type'] or "crash" in event['event_type'] else
                    YELLOW if "failed" in event['event_type'] else
                    CYAN
                )
                print(f"{color}  🕒 {event['timestamp']} | "
                      f"{event['source'].upper():<6} | "
                      f"{event['event_type']:<14} | "
                      f"{event['message']}{RESET}")
            print(f"{'-'*50}")

    print(f"\n{GREEN}✅ Log correlation complete.{RESET}")
    print(f"{BLUE}{'='*46}{RESET}")


if __name__ == "__main__":
    main()



