import argparse


def main():
    parser = argparse.ArgumentParser(description="Reproducible N-BaIoT cyber-audit experiment")
    parser.add_argument("command", choices=["prepare", "pilot", "freeze", "run", "report", "verify"])
    parser.add_argument("--devices", type=int, nargs="+")
    parser.add_argument("--seeds", type=int, nargs="+")
    args = parser.parse_args()
    if args.command == "prepare":
        from .prepare import prepare
        prepare()
    elif args.command in ("pilot", "freeze", "run"):
        from .experiment import pilot, freeze, run
        if args.command == "pilot":
            pilot()
        elif args.command == "freeze":
            freeze()
        else:
            run(args.devices, args.seeds)
    else:
        from .report import report, verify
        (report if args.command == "report" else verify)()


if __name__ == "__main__":
    main()
