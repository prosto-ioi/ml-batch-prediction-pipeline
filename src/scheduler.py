"""Python scheduler: runs the batch prediction job every N minutes.

Uses only the standard library (no extra packages), so it works on
Windows, Linux and macOS. Stop it with Ctrl+C.

Usage:
    python -m src.scheduler                    # every 5 minutes (default)
    python -m src.scheduler --interval 10      # every 10 minutes
    python -m src.scheduler --simulate 5       # also insert 5 new rows before each run
    python -m src.scheduler --interval 0.1 --max-runs 3   # quick demo (every 6 s)
"""
import argparse
import logging
import time
from datetime import datetime, timedelta

from src.batch_predict import run_batch
from src.config import SCHEDULE_INTERVAL_MINUTES
from src.generate_new_data import add_random_rows

log = logging.getLogger("scheduler")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run batch predictions on a schedule")
    parser.add_argument("--interval", type=float, default=SCHEDULE_INTERVAL_MINUTES,
                        help="minutes between runs (default from config: %(default)s)")
    parser.add_argument("--simulate", type=int, default=0,
                        help="insert N simulated new rows before every run")
    parser.add_argument("--max-runs", type=int, default=0,
                        help="stop after N runs (0 = run forever)")
    args = parser.parse_args()

    interval = timedelta(minutes=args.interval)
    log.info("Scheduler started: every %s min, simulate=%d", args.interval, args.simulate)

    runs = 0
    next_run = datetime.now()
    try:
        while True:
            now = datetime.now()
            if now >= next_run:
                runs += 1
                log.info("=== Scheduled run #%d ===", runs)
                try:
                    if args.simulate:
                        add_random_rows(args.simulate)
                        log.info("Simulated %d new input rows", args.simulate)
                    run_batch()
                except Exception:
                    # one failed run must not kill the scheduler
                    log.exception("Run #%d failed, will retry next time", runs)
                if args.max_runs and runs >= args.max_runs:
                    log.info("Reached max runs (%d), stopping", args.max_runs)
                    break
                # schedule from the planned time, so runs do not drift
                next_run += interval
                while next_run <= datetime.now():
                    next_run += interval
                log.info("Next run at %s", next_run.strftime("%H:%M:%S"))
            time.sleep(min(1.0, max(0.0, (next_run - datetime.now()).total_seconds())))
    except KeyboardInterrupt:
        log.info("Scheduler stopped by user")


if __name__ == "__main__":
    main()
