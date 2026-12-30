import argparse
import sys

from execution import execute_program
from parser import load_program


def parse_args():
    parser = argparse.ArgumentParser(description="MARIE275 Interpreter")
    parser.add_argument("program", help="Path to .mas file")
    parser.add_argument("--input", nargs="*", type=int, default=[], help="Input integers")
    parser.add_argument("--trace", action="store_true", help="Print execution trace to stderr")
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        program = load_program(args.program)
    except (FileNotFoundError, OSError):
        print(f"Error (line 0): File not found '{args.program}'", file=sys.stderr)
        sys.exit(1)

    try:
        memory, symbols, source_lines = program

        execute_program(
            memory,
            source_lines,
            inputs=args.input,
            trace=args.trace,
            labels=symbols,
        )
    except Exception as e:
        msg = str(e)
        if not msg.startswith("Error"):
            msg = f"Error: {msg}"
        print(msg, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
