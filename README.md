# MARIE275 Interpreter

This program reads a MARIE275 assembly file (.mas) and runs it.
It is written in Python 3.

## Files
- parser.py: reads the file and loads it into memory
- alu_275.py: arithmetic, logic, Load, Store and Clear
- execution.py: runs the instructions one by one
- interpreter.py: runs the program

## How to run
    python3 interpreter.py program.mas

## Options
Give values to Input, in order:

    python3 interpreter.py program.mas --input 6 7

Print every step:

    python3 interpreter.py program.mas --trace

## How to run the tests
The tests are in the test_cases folder.
The first line of each test shows its input values.

    python3 interpreter.py test_cases/test1.mas

Compare the result with test_cases/test1_output.txt.
