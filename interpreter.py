import argparse
import sys

from execution import ExecutionError, execute_program
import alu_275
from parser import load_program


def parse_inputs(raw_inputs):
    if not raw_inputs:
        return []
    values = []
    for item in raw_inputs:
        try:
            val = int(item)
        except ValueError:
            print(f"Error (line 0): Invalid input '{item}'", file=sys.stderr)
            sys.exit(1)
        if not (-32768 <= val <= 32767):
            print(f"Error (line 0): Input out of range '{item}'", file=sys.stderr)
            sys.exit(1)
        values.append(val)
    return values


def main():
    parser = argparse.ArgumentParser(description="MARIE275 Interpreter")
    parser.add_argument("program", help="Path to .mas file")
    parser.add_argument("--input", nargs="*", default=[], help="Input values in order")
    parser.add_argument("--trace", action="store_true", help="Print step trace to stderr")
    args = parser.parse_args()

    inputs = parse_inputs(args.input)

    try:
        memory, _symbols, source_lines = load_program(args.program)
        execute_program(memory, source_lines, inputs=inputs, trace=args.trace)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
    except ExecutionError as e:
        print(f"Error (line {e.line}): {e.message}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
