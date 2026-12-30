import sys
import alu_275

MAX_STEPS = 100_000


class ExecutionError(Exception):
    def __init__(self, line: int, message: str):
        super().__init__(message)
        self.line = line
        self.message = message


def _normalize_labels(labels) -> dict[int, str]:
    """يدعم {addr: label} أو {label: addr} ويرجع {addr: label}."""
    if not labels or not isinstance(labels, dict):
        return {}
    normalized = {}
    for k, v in labels.items():
        if isinstance(k, int) and isinstance(v, str):
            normalized[k] = v
        elif isinstance(v, int) and isinstance(k, str):
            normalized[v] = k
    return normalized


def format_trace(addr: int, entry, ac: int, labels: dict[int, str] | None = None) -> str:
    label_map = _normalize_labels(labels)
    if isinstance(entry, tuple):
        op, arg = entry
        if arg is None:
            inst_str = op.title()
        elif op == "SKIPCOND":
            inst_str = f"Skipcond {arg:03X}"
        else:
            target = label_map.get(arg, f"{arg:03X}")
            inst_str = f"{op.title()} {target}"
    else:
        inst_str = str(entry)
    return f"{addr:03X} {inst_str} AC={ac}"


def execute_program(memory, source_lines, inputs=None, trace=False, start_pc=0, labels=None):
    inputs = list(inputs) if inputs is not None else []
    label_map = _normalize_labels(labels)
    input_idx = 0
    ac = 0
    pc = start_pc
    steps = 0
    last_inst_line = source_lines.get(start_pc, 1)

    ALU_OPS = {"LOAD", "STORE", "CLEAR", "ADD", "SUBT", "MULT", "DIV", "AND", "OR", "NOT"}

    while True:
        if not (0 <= pc < len(memory)):
            raise ExecutionError(last_inst_line, "Executing data")

        line_no = source_lines.get(pc, last_inst_line)
        entry = memory[pc]

        if not isinstance(entry, tuple):
            raise ExecutionError(line_no, "Executing data")

        steps += 1
        if steps > MAX_STEPS:
            raise ExecutionError(line_no, "Too many steps")

        inst_addr = pc
        op, arg = entry
        pc = (pc + 1) & 0xFFF
        last_inst_line = line_no

        if op in ALU_OPS:
            if op == "STORE":
                if not (0 <= arg < len(memory)):
                    raise ExecutionError(line_no, "Address out of range")
                ac = alu_275.wrap(ac)
            try:
                ac = alu_275.execute(op, ac, arg, memory)
            except ZeroDivisionError:
                raise ExecutionError(line_no, "Division by zero")
            except ValueError as e:
                raise ExecutionError(line_no, str(e))
            except IndexError:
                raise ExecutionError(line_no, "Address out of range")

            if op in {"AND", "OR", "NOT"}:
                ac = alu_275.wrap(ac)

        elif op == "INPUT":
            if input_idx >= len(inputs):
                raise ExecutionError(line_no, "No input left")
            ac = alu_275.wrap(inputs[input_idx])
            input_idx += 1

        elif op == "OUTPUT":
            print(ac)

        elif op == "JUMP":
            if not (0 <= arg < len(memory)):
                raise ExecutionError(line_no, "Address out of range")
            pc = arg

        elif op == "SKIPCOND":
            if arg == 0x000:
                if ac < 0:
                    pc = (pc + 1) & 0xFFF
            elif arg == 0x400:
                if ac == 0:
                    pc = (pc + 1) & 0xFFF
            elif arg == 0x800:
                if ac > 0:
                    pc = (pc + 1) & 0xFFF
            else:
                raise ExecutionError(line_no, "Invalid Skipcond condition")

        elif op == "HALT":
            if trace:
                print(format_trace(inst_addr, entry, ac, label_map), file=sys.stderr)
            break

        else:
            raise ExecutionError(line_no, "Unknown instruction")

        if trace:
            print(format_trace(inst_addr, entry, ac, label_map), file=sys.stderr)

    return ac
