import argparse
import json

import speechmetrics as sm


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute speech metrics")
    parser.add_argument(
        "--metrics",
        default="absolute",
        help="Metric selector, e.g., 'absolute', 'relative', 'srmr', 'mosnet'",
    )
    parser.add_argument(
        "--window",
        type=float,
        default=5.0,
        help="Window length in seconds (use None to process whole file)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging from metrics",
    )
    parser.add_argument(
        "--rate",
        type=int,
        default=None,
        help="Sampling rate when providing arrays (ignored for file paths)",
    )
    parser.add_argument(
        "paths", nargs="+", help="One (absolute) or two (relative) paths"
    )

    args = parser.parse_args()

    metrics = sm.load(args.metrics, args.window, verbose=args.verbose)

    if len(args.paths) == 1:
        result = metrics(args.paths[0], rate=args.rate)
    elif len(args.paths) == 2:
        # estimate first, reference second
        result = metrics(args.paths[0], args.paths[1], rate=args.rate)
    else:
        parser.error("Provide 1 path (absolute) or 2 paths (relative)")
        return

    def _to_serializable(value):
        try:
            import numpy as np  # local import to avoid hard dependency here

            if isinstance(value, np.ndarray):
                return value.tolist()
        except Exception:
            pass
        try:
            return float(value)
        except Exception:
            return value

    print(json.dumps({k: _to_serializable(v) for k, v in result.items()}))


if __name__ == "__main__":
    main()
