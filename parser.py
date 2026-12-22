import re

ADDRESS_OPS = {
    "LOAD", "STORE", "ADD", "SUBT", "MULT",
    "DIV", "AND", "OR", "JUMP"
}
NO_ARG = {"CLEAR", "NOT", "INPUT", "OUTPUT", "HALT"}

def load_program(filename):
    rows = []
    symbols = {}
    memory = [None] * 4096
    source_lines = {}

    def fail(n, message):
        raise ValueError(f"Error (line {n}): {message}")

    
    with open(filename, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            line = raw.split("/")[0].strip()
            if not line:
                continue

            address = len(rows)
            if address >= 4096:
                fail(n, "Memory limit exceeded")

            if "," in line:
                label, line = map(str.strip, line.split(",", 1))
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", label):
                    fail(n, "Invalid label")
                if label in symbols:
                    fail(n, "Duplicate label")
                symbols[label] = address

            if not line:
                fail(n, "Label with no instruction")

            rows.append((n, line))
            source_lines[address] = n

    for address, (n, line) in enumerate(rows):
        parts = line.split()
        op = parts[0].upper()

        if op in NO_ARG:
            if len(parts) != 1:
                fail(n, "Extra operand")
            memory[address] = (op, None)

        elif op in ADDRESS_OPS:
            if len(parts) != 2:
                fail(n, "Expected one operand")
            arg = parts[1]
            if arg in symbols:
                target = symbols[arg]
            elif re.fullmatch(r"[0-9A-Fa-f]+", arg):
                target = int(arg, 16)
                if target > 0xFFF:
                    fail(n, "Address out of range")
            else:
                fail(n, "Undefined label")
            memory[address] = (op, target)

        elif op == "SKIPCOND":
            if len(parts) != 2 or parts[1] not in {"000", "400", "800"}:
                fail(n, "Invalid Skipcond condition")
            memory[address] = (op, int(parts[1], 16))

        elif op in {"DEC", "HEX"}:
            if len(parts) != 2:
                fail(n, "Expected one number")
            pattern = r"[+-]?[0-9]+" if op == "DEC" else r"[0-9A-Fa-f]+"
            if not re.fullmatch(pattern, parts[1]):
                fail(n, "Invalid number")
            value = int(parts[1], 10 if op == "DEC" else 16)
            if op == "DEC" and not -32768 <= value <= 32767:
                fail(n, "Number out of range")
            if op == "HEX":
                if value > 65535:
                    fail(n, "Number out of range")
                if value >= 32768:
                    value -= 65536
            memory[address] = value

        else:
            fail(n, "Unknown instruction")

    return memory, symbols, source_lines
