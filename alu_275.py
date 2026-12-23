def wrap(n):
    return (n + 32768) % 65536 - 32768

def add(ac, x):
    return wrap(ac + x)

def subt(ac, x):
    return wrap(ac - x)

def mult(ac, x):
    return wrap(ac * x)

def div(ac, x):
    if x == 0:
        raise ZeroDivisionError("Division by zero")
    return wrap(int(ac / x))

def and_op(ac, x):
    return ac & x

def or_op(ac, x):
    return ac | x

def not_op(ac):
    return ~ac

def execute(name, ac, address, memory):
    if name == "load":
        return memory[address]
    if name == "store":
        memory[address] = ac
        return ac
    if name == "clear":
        return 0
    if name == "not":
        return not_op(ac)

    x = memory[address]
    if name == "add":
        return add(ac, x)
    if name == "subt":
        return subt(ac, x)
    if name == "mult":
        return mult(ac, x)
    if name == "div":
        return div(ac, x)
    if name == "and":
        return and_op(ac, x)
    if name == "or":
        return or_op(ac, x)

memory[4] = 5
memory[5] = 7

ac = execute("load", 0, 4, memory)
ac = execute("add", ac, 5, memory)
print(ac)
execute("store", ac, 6, memory)
print(memory[6])

