"""Execute the authorised main experiment, resume safely after interruption."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

from cyber_audit.prepare import prepare
from cyber_audit.experiment import pilot, freeze, run
from cyber_audit.common import REPORTS, CONFIG, log
from cyber_audit.report import report, verify

if __name__ == "__main__":
    prepare()
    if not (REPORTS / "pilot_resources.json").exists() and not CONFIG.exists():
        pilot()
    freeze()
    run()
    report()
    verify()
    log("MAIN EXPERIMENT COMPLETE")
