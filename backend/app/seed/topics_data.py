"""Curriculum topics and rich TheoryLesson definitions for all 10 Python topics."""

TOPICS = [
    {
        "slug": "python-fundamentals",
        "title": "Python Fundamentals",
        "short_title": "Basics",
        "order_index": 1,
        "level": "Beginner",
        "description": "Variables, data types, input/output, type conversion, operators, and built-in functions.",
        "icon_name": "terminal",
        "estimated_hours": 5,
    },
    {
        "slug": "conditional-statements",
        "title": "Conditional Statements",
        "short_title": "Conditionals",
        "order_index": 2,
        "level": "Beginner",
        "description": "Decision making with if, if-else, if-elif-else, nested conditions, and logical operators.",
        "icon_name": "git-branch",
        "estimated_hours": 5,
    },
    {
        "slug": "loops-and-patterns",
        "title": "Loops and Patterns",
        "short_title": "Loops",
        "order_index": 3,
        "level": "Beginner",
        "description": "for loops, while loops, range(), loop control (break/continue/pass), nested loops, and patterns.",
        "icon_name": "repeat",
        "estimated_hours": 7,
    },
    {
        "slug": "strings",
        "title": "Strings",
        "short_title": "Strings",
        "order_index": 4,
        "level": "Beginner",
        "description": "Indexing, slicing, traversal, string methods, formatting, and text problem solving.",
        "icon_name": "type",
        "estimated_hours": 6,
    },
    {
        "slug": "lists-tuples-sets",
        "title": "Lists, Tuples and Sets",
        "short_title": "Lists & Sets",
        "order_index": 5,
        "level": "Intermediate",
        "description": "Mutable sequences, slicing, nested lists, immutable tuples, and unique mathematical sets.",
        "icon_name": "layers",
        "estimated_hours": 8,
    },
    {
        "slug": "dictionaries",
        "title": "Dictionaries",
        "short_title": "Dictionaries",
        "order_index": 6,
        "level": "Intermediate",
        "description": "Key-value mapping, dictionary methods, nested dictionaries, and frequency counting.",
        "icon_name": "book-key",
        "estimated_hours": 7,
    },
    {
        "slug": "functions-and-recursion",
        "title": "Functions and Recursion",
        "short_title": "Functions",
        "order_index": 7,
        "level": "Intermediate",
        "description": "Parameters, return values, *args/**kwargs, lambda, variable scope, and recursive thinking.",
        "icon_name": "cpu",
        "estimated_hours": 8,
    },
    {
        "slug": "advanced-python",
        "title": "Advanced Python",
        "short_title": "Advanced",
        "order_index": 8,
        "level": "Advanced",
        "description": "Comprehensions, iterators, generators, exception handling, file handling, modules, and OOP.",
        "icon_name": "sparkles",
        "estimated_hours": 9,
    },
    {
        "slug": "searching-and-sorting",
        "title": "Searching and Sorting",
        "short_title": "Search & Sort",
        "order_index": 9,
        "level": "Advanced",
        "description": "Time & space complexity, linear/binary search, and classic sorting algorithms.",
        "icon_name": "arrow-up-down",
        "estimated_hours": 8,
    },
    {
        "slug": "dsa-problem-solving",
        "title": "DSA Problem Solving",
        "short_title": "DSA",
        "order_index": 10,
        "level": "Advanced",
        "description": "Arrays, hashing, two pointers, sliding window, stacks, queues, backtracking, trees, and graphs.",
        "icon_name": "network",
        "estimated_hours": 14,
    },
]


def _lesson(
    topic_slug,
    order_index,
    title,
    subtitle,
    level,
    introduction,
    definition,
    why_used,
    where_used,
    syntax,
    examples,
    step_by_step,
    dry_run,
    expected_output,
    common_mistakes,
    comparisons,
    real_world_apps,
    knowledge_check,
):
    return {
        "topic_slug": topic_slug,
        "order_index": order_index,
        "title": title,
        "subtitle": subtitle,
        "level": level,
        "introduction": introduction,
        "definition": definition,
        "why_used": why_used,
        "where_used": where_used,
        "syntax": syntax,
        "examples": examples,
        "step_by_step": step_by_step,
        "dry_run": dry_run,
        "expected_output": expected_output,
        "common_mistakes": common_mistakes,
        "comparisons": comparisons,
        "real_world_apps": real_world_apps,
        "knowledge_check": knowledge_check,
    }


LESSONS = [
    # 1. Python Fundamentals
    _lesson(
        "python-fundamentals",
        1,
        "Variables, Data Types & I/O",
        "Store values in memory, read user input, and convert between types safely.",
        "Beginner",
        "Every Python program receives data, stores it in named containers, transforms it, and prints a result.",
        "A variable is a named reference to a value stored in memory. Python is dynamically typed, meaning a variable's type (`int`, `float`, `str`, `bool`) is inferred from its assigned value.",
        [
            "Store and reuse values without repeating calculations.",
            "Give meaningful names to numbers, text, and flags.",
            "Convert raw text from `input()` into integers or floats for math.",
        ],
        [
            "Reading competitive programming or user input via `input()`.",
            "Performing arithmetic, unit conversions, and percentage calculations.",
            "Formatting clean output with f-strings.",
        ],
        "name = input().strip()\nage = int(input())\nscore = float(input())\nprint(f\"{name} scored {score:.1f}\")",
        [
            {
                "title": "Read two numbers and print their sum",
                "code": "a = int(input())\nb = int(input())\ntotal = a + b\nprint(total)",
                "output": "15",
                "explanation": "input() returns strings like '7' and '8'; int() converts them before adding.",
            },
            {
                "title": "Swap two variables cleanly",
                "code": "x, y = 10, 25\nx, y = y, x\nprint(x, y)",
                "output": "25 10",
                "explanation": "Tuple unpacking swaps values in a single line without a temporary variable.",
            },
        ],
        [
            {"step": 1, "title": "Read raw text", "detail": "input() reads a line from standard input as a string (str)."},
            {"step": 2, "title": "Convert type", "detail": "Wrap with int() or float() when numeric math is needed."},
            {"step": 3, "title": "Compute result", "detail": "Apply arithmetic (+, -, *, /, //, %, **) using operator precedence."},
            {"step": 4, "title": "Display output", "detail": "Use print() or f-strings to output the exact required format."},
        ],
        [
            {"step": "1", "variables": "a = '7'", "condition": "input() returns str", "output": "-", "note": "Raw text read"},
            {"step": "2", "variables": "a = 7, b = 8", "condition": "int() cast", "output": "-", "note": "Converted to integers"},
            {"step": "3", "variables": "total = 15", "condition": "a + b", "output": "15", "note": "Printed to stdout"},
        ],
        "15",
        [
            {
                "mistake": "Adding input() strings without int()",
                "wrong_code": "a = input()\nb = input()\nprint(a + b)  # '7' + '8' -> '78'",
                "fix_code": "a = int(input())\nb = int(input())\nprint(a + b)",
                "reason": "The + operator concatenates strings instead of adding numbers.",
            },
            {
                "mistake": "Confusing / (float division) with // (integer floor division)",
                "wrong_code": "print(7 / 2)  # 3.5",
                "fix_code": "print(7 // 2)  # 3",
                "reason": "/ always produces a float in Python 3, whereas // produces the floored integer quotient.",
            },
        ],
        [
            {"concept_a": "int()", "concept_b": "float()", "difference": "Whole numbers vs decimal numbers", "when_to_use": "Use int for counts/indices and float for averages/prices."},
            {"concept_a": "/", "concept_b": "//", "difference": "True division vs floor division", "when_to_use": "Use // when the problem asks for an integer quotient."},
        ],
        [
            {"domain": "Finance & Billing", "use_case": "Calculating taxes, discounts, and rounded totals."},
            {"domain": "Data Pipelines", "use_case": "Parsing raw CSV text fields into typed numeric values."},
        ],
        [
            {
                "question": "What does type(input()) always return in Python 3?",
                "options": ["int", "str", "float", "Depends on what the user types"],
                "correct_index": 1,
                "explanation": "input() always returns a string (str); you must cast it explicitly.",
            },
            {
                "question": "What is the value of 17 % 5?",
                "options": ["3", "2", "3.4", "1"],
                "correct_index": 1,
                "explanation": "17 divided by 5 leaves a remainder of 2.",
            },
        ],
    ),
    _lesson(
        "python-fundamentals",
        2,
        "Operators & Built-in Functions",
        "Master arithmetic, comparison, logical operators, and essential built-ins like abs, min, max, round.",
        "Beginner",
        "Operators let you combine values into expressions, while built-in functions solve common tasks concisely.",
        "Operators are special symbols (+, %, ==, and, or) that perform computations; built-in functions (len, min, max, sum, abs, round) are always available without importing any module.",
        [
            "Write concise, readable expressions without reinventing basic math.",
            "Compare values accurately to drive program decisions.",
            "Use built-in functions like min(), max(), and abs() reliably.",
        ],
        [
            "Checking divisibility with the modulo operator %.",
            "Finding extremes using min() and max().",
            "Computing distances with abs(a - b).",
        ],
        "diff = abs(a - b)\nrem = a % b\npower = a ** 2\nbiggest = max(a, b, c)",
        [
            {
                "title": "Digit extraction with // and %",
                "code": "n = 482\nlast_digit = n % 10\nremaining = n // 10\nprint(last_digit, remaining)",
                "output": "2 48",
                "explanation": "% 10 extracts the last digit; // 10 removes it.",
            }
        ],
        [
            {"step": 1, "title": "Evaluate parentheses", "detail": "Expressions inside () always run first."},
            {"step": 2, "title": "Exponents & unary signs", "detail": "** runs before *, /, //, %."},
            {"step": 3, "title": "Addition & subtraction", "detail": "+ and - run after multiplication/division."},
        ],
        [
            {"step": "1", "variables": "n = 482", "condition": "n % 10", "output": "-", "note": "482 mod 10 = 2"},
            {"step": "2", "variables": "last_digit = 2, remaining = 48", "condition": "n // 10", "output": "2 48", "note": "Printed"},
        ],
        "2 48",
        [
            {
                "mistake": "Using ^ for exponentiation instead of **",
                "wrong_code": "print(2 ^ 3)  # bitwise XOR = 1",
                "fix_code": "print(2 ** 3)  # 8",
                "reason": "In Python, ^ is bitwise XOR; ** is exponentiation.",
            }
        ],
        [
            {"concept_a": "=", "concept_b": "==", "difference": "Assignment vs Equality check", "when_to_use": "Use = to store a value, == to compare two values."},
        ],
        [
            {"domain": "Time & Scheduling", "use_case": "Converting total minutes into hours (// 60) and minutes (% 60)."},
        ],
        [
            {
                "question": "Which expression computes 3 raised to the power 4 in Python?",
                "options": ["3 ^ 4", "3 ** 4", "pow(4, 3)", "3 * 4"],
                "correct_index": 1,
                "explanation": "** is Python's exponentiation operator (3 ** 4 = 81).",
            }
        ],
    ),
    # 2. Conditional Statements
    _lesson(
        "conditional-statements",
        1,
        "If, Elif, Else & Logical Conditions",
        "Control program flow using boolean expressions, multi-branch checks, and nested conditions.",
        "Beginner",
        "Real programs rarely run the exact same steps for every input—they inspect conditions and choose a branch.",
        "Conditional statements (`if`, `elif`, `else`) execute indented code blocks only when a boolean expression evaluates to `True`.",
        [
            "Validate inputs and handle edge cases (like zero or negative numbers).",
            "Classify values into grades, categories, or ranges.",
            "Combine multiple rules with `and`, `or`, and `not`.",
        ],
        [
            "Checking leap years, triangle validity, and parity.",
            "Implementing pricing rules, discounts, and eligibility checks.",
        ],
        "if condition_1:\n    # runs when condition_1 is True\nelif condition_2:\n    # runs when condition_1 is False and condition_2 is True\nelse:\n    # fallback when all above are False",
        [
            {
                "title": "Classify a number as Positive, Negative, or Zero",
                "code": "n = int(input())\nif n > 0:\n    print('Positive')\nelif n < 0:\n    print('Negative')\nelse:\n    print('Zero')",
                "output": "Positive",
                "explanation": "Only the first True branch executes; remaining elif/else blocks are skipped.",
            }
        ],
        [
            {"step": 1, "title": "Evaluate top condition", "detail": "Python checks the if expression first."},
            {"step": 2, "title": "Check elif chain in order", "detail": "If previous branches were False, each elif is tested top-to-bottom."},
            {"step": 3, "title": "Run else fallback", "detail": "If no condition matched, the optional else block runs."},
        ],
        [
            {"step": "1", "variables": "n = -5", "condition": "n > 0 -> False", "output": "-", "note": "Skip Positive"},
            {"step": "2", "variables": "n = -5", "condition": "n < 0 -> True", "output": "Negative", "note": "Execute elif & exit"},
        ],
        "Negative",
        [
            {
                "mistake": "Ordering specific conditions after broader ones",
                "wrong_code": "if score >= 60:\n    print('Pass')\nelif score >= 90:\n    print('A')  # unreachable!",
                "fix_code": "if score >= 90:\n    print('A')\nelif score >= 60:\n    print('Pass')",
                "reason": "Always place the strictest/highest condition first in an if-elif chain.",
            },
            {
                "mistake": "Using independent if statements instead of elif",
                "wrong_code": "if n % 2 == 0: ...\nif n % 3 == 0: ...  # both can fire",
                "fix_code": "Use elif when branches are mutually exclusive.",
                "reason": "Separate if blocks are all evaluated independently.",
            },
        ],
        [
            {"concept_a": "if-elif-else", "concept_b": "Nested if", "difference": "Flat mutually-exclusive branches vs dependent inner checks", "when_to_use": "Use elif for flat alternatives and nested if when the second check only makes sense if the first passed."},
        ],
        [
            {"domain": "Authentication & Access Control", "use_case": "Checking account status, role, and token validity."},
        ],
        [
            {
                "question": "In `if x > 10 and y < 5:`, when is the block executed?",
                "options": ["When either condition is True", "Only when both conditions are True", "Only when x > 10 is False", "Never"],
                "correct_index": 1,
                "explanation": "Logical `and` requires both operands to be True.",
            }
        ],
    ),
    # 3. Loops and Patterns
    _lesson(
        "loops-and-patterns",
        1,
        "For Loops, While Loops & Loop Control",
        "Repeat tasks deterministically with range(), iterate until a condition changes, and use break/continue.",
        "Beginner",
        "Loops let a few lines of Python process hundreds or millions of values automatically.",
        "A `for` loop iterates over a sequence (like `range(n)`), while a `while` loop repeats as long as a condition remains `True`.",
        [
            "Avoid copying and pasting repetitive code.",
            "Accumulate sums, products, counts, and maximums.",
            "Stop early with `break` or skip items with `continue`.",
        ],
        [
            "Computing factorials, Fibonacci sequences, and digit sums.",
            "Validating repeated input until a sentinel value appears.",
        ],
        "for i in range(start, stop, step):\n    if skip_cond:\n        continue\n    if stop_cond:\n        break",
        [
            {
                "title": "Sum of digits using a while loop",
                "code": "n = 538\ntotal = 0\nwhile n > 0:\n    total += n % 10\n    n //= 10\nprint(total)",
                "output": "16",
                "explanation": "Each iteration extracts the last digit and shrinks n until n reaches 0.",
            }
        ],
        [
            {"step": 1, "title": "Initialize accumulator", "detail": "Set total = 0 or count = 0 before the loop starts."},
            {"step": 2, "title": "Check loop boundary", "detail": "Ensure range() stop value or while condition terminates."},
            {"step": 3, "title": "Update loop state", "detail": "In while loops, always update the loop variable to prevent infinite loops."},
        ],
        [
            {"step": "1", "variables": "n = 538, total = 0", "condition": "n > 0 (True)", "output": "-", "note": "total += 8 -> 8, n = 53"},
            {"step": "2", "variables": "n = 53, total = 8", "condition": "n > 0 (True)", "output": "-", "note": "total += 3 -> 11, n = 5"},
            {"step": "3", "variables": "n = 5, total = 11", "condition": "n > 0 (True)", "output": "-", "note": "total += 5 -> 16, n = 0"},
            {"step": "4", "variables": "n = 0, total = 16", "condition": "n > 0 (False)", "output": "16", "note": "Loop exits"},
        ],
        "16",
        [
            {
                "mistake": "Off-by-one error with range()",
                "wrong_code": "for i in range(1, n):  # misses n!",
                "fix_code": "for i in range(1, n + 1):  # includes n",
                "reason": "range(start, stop) excludes the stop value.",
            }
        ],
        [
            {"concept_a": "for loop", "concept_b": "while loop", "difference": "Known iteration count/sequence vs condition-driven repetition", "when_to_use": "Use `for` for counting or iterating items; use `while` when you don't know how many steps it takes to finish (e.g. digit extraction)."},
        ],
        [
            {"domain": "Simulations & Games", "use_case": "Running frames or retry attempts until a goal state is reached."},
        ],
        [
            {
                "question": "What numbers does `range(2, 9, 2)` generate?",
                "options": ["2, 4, 6, 8", "2, 4, 6", "2, 3, 4, 5, 6, 7, 8", "0, 2, 4, 6, 8"],
                "correct_index": 0,
                "explanation": "Starts at 2, steps by 2, stops before 9 -> 2, 4, 6, 8.",
            }
        ],
    ),
    _lesson(
        "loops-and-patterns",
        2,
        "Nested Loops & Pattern Printing",
        "Master 2D row-and-column iteration to build star pyramids, number grids, and matrices.",
        "Intermediate",
        "When a single repetition isn't enough—such as printing rows and columns—we place one loop inside another.",
        "Nested loops are loops inside another loop. The outer loop controls the rows, and the inner loop runs completely for each row to build columns.",
        [
            "Work with two levels of repetition cleanly.",
            "Solve pattern, grid, and pair-comparison problems.",
        ],
        [
            "Star and number triangle/pyramid patterns.",
            "Comparing every pair (i, j) or scanning 2D grids.",
        ],
        "for i in range(n):\n    for j in range(m):\n        print('*', end=' ')\n    print()",
        [
            {
                "title": "Print a 3x3 star grid",
                "code": "for i in range(3):\n    for j in range(3):\n        print('*', end=' ')\n    print()",
                "output": "* * *\n* * *\n* * *",
                "explanation": "end=' ' keeps stars on the same row; the outer print() moves to the next line.",
            }
        ],
        [
            {"step": 1, "title": "Identify row count", "detail": "Outer loop runs from row 1 to n."},
            {"step": 2, "title": "Express spaces & symbols in terms of row i", "detail": "Write formulas like (n - i) spaces and (2*i - 1) stars."},
            {"step": 3, "title": "Print newline after inner loop", "detail": "Call print() once per row."},
        ],
        [
            {"step": "1", "variables": "i = 0, j = 0..2", "condition": "row 0", "output": "* * *", "note": "Inner loop completes 3 stars"},
            {"step": "2", "variables": "i = 1, j = 0..2", "condition": "row 1", "output": "* * *", "note": "Second row printed"},
            {"step": "3", "variables": "i = 2, j = 0..2", "condition": "row 2", "output": "* * *", "note": "Third row printed"},
        ],
        "* * *\n* * *\n* * *",
        [
            {
                "mistake": "Forgetting print() at the end of the outer loop",
                "wrong_code": "for i in range(3):\n    for j in range(3):\n        print('*', end=' ')",
                "fix_code": "Add print() indented under the outer loop.",
                "reason": "Without a newline after each row, everything prints on one long line.",
            }
        ],
        [
            {"concept_a": "Single loop", "concept_b": "Nested loop", "difference": "O(N) linear pass vs O(N*M) 2D pass", "when_to_use": "Use nested loops for grids, patterns, or all-pairs checks."},
        ],
        [
            {"domain": "Image Processing & Grids", "use_case": "Iterating over pixel rows and columns or game boards."},
        ],
        [
            {
                "question": "If the outer loop runs 4 times and the inner loop runs 5 times, how many times does the inner body execute?",
                "options": ["9", "20", "4", "5"],
                "correct_index": 1,
                "explanation": "For each of the 4 outer iterations, the inner loop runs 5 times (4 * 5 = 20).",
            }
        ],
    ),
    # 4. Strings
    _lesson(
        "strings",
        1,
        "Indexing, Slicing & String Methods",
        "Inspect characters, extract substrings with slice syntax, and transform text immutably.",
        "Beginner",
        "Text processing is everywhere—from validating passwords to parsing logs and solving palindrome challenges.",
        "A Python `str` is an immutable, ordered sequence of Unicode characters indexed from `0` (left) and `-1` (right).",
        [
            "Extract prefixes, suffixes, and reversed strings in one slice.",
            "Clean, split, join, and search text using built-in methods.",
        ],
        [
            "Palindrome verification, anagram checks, and word counting.",
            "Parsing user input lines and formatting outputs.",
        ],
        "s[start:stop:step]\ns.lower()\ns.strip()\ns.split()\n' '.join(words)",
        [
            {
                "title": "Reverse and palindrome check",
                "code": "s = 'madam'\nis_pal = (s == s[::-1])\nprint(is_pal)",
                "output": "True",
                "explanation": "s[::-1] steps backwards by -1 to produce a reversed copy of s.",
            }
        ],
        [
            {"step": 1, "title": "Remember immutability", "detail": "Methods like s.lower() return a NEW string; they do not modify s in place."},
            {"step": 2, "title": "Use slicing carefully", "detail": "s[a:b] includes index a and excludes index b."},
        ],
        [
            {"step": "1", "variables": "s = 'logic'", "condition": "s[1:4]", "output": "'ogi'", "note": "Indices 1, 2, 3"},
            {"step": "2", "variables": "s[::-1]", "condition": "step = -1", "output": "'cigol'", "note": "Full reverse"},
        ],
        "True",
        [
            {
                "mistake": "Trying to mutate a character in a string",
                "wrong_code": "s = 'hello'\ns[0] = 'H'  # TypeError!",
                "fix_code": "s = 'H' + s[1:]",
                "reason": "Strings are immutable in Python; build a new string or convert to a list first.",
            }
        ],
        [
            {"concept_a": "s.split()", "concept_b": "s.split(' ')", "difference": "Splits on any whitespace and ignores extra spaces vs splits on every single space", "when_to_use": "Prefer s.split() when parsing words with unknown spacing."},
        ],
        [
            {"domain": "Search & NLP", "use_case": "Normalizing user queries, tokenizing sentences, and validating emails."},
        ],
        [
            {
                "question": "What does `'Python'[1:4]` evaluate to?",
                "options": ["'Pyt'", "'yth'", "'ytho'", "'tho'"],
                "correct_index": 1,
                "explanation": "Index 1 is 'y', 2 is 't', 3 is 'h' (index 4 'o' is excluded).",
            }
        ],
    ),
    # 5. Lists, Tuples and Sets
    _lesson(
        "lists-tuples-sets",
        1,
        "Lists, Tuples & Sets",
        "Choose the right collection: ordered mutable lists, fixed tuples, or fast unique sets.",
        "Intermediate",
        "Python gives you three fundamental collection types, each optimized for a different job.",
        "A `list` is ordered and mutable (`[...]`); a `tuple` is ordered and immutable (`(...)`); a `set` is unordered and stores only unique hashable items (`{...}`).",
        [
            "Store dynamic sequences of items in lists.",
            "Protect fixed records with tuples.",
            "Remove duplicates and check membership in O(1) average time with sets.",
        ],
        [
            "Finding unique elements, set intersections, and rotating arrays.",
            "Representing 2D matrices using nested lists.",
        ],
        "nums = [1, 2, 3]\nnums.append(4)\npair = (10, 20)\nunique_vals = set(nums)",
        [
            {
                "title": "Common elements between two lists",
                "code": "a = [1, 2, 3, 4]\nb = [3, 4, 5, 6]\ncommon = sorted(set(a) & set(b))\nprint(common)",
                "output": "[3, 4]",
                "explanation": "Converting to sets lets us compute intersection with & in linear time.",
            }
        ],
        [
            {"step": 1, "title": "Pick container by need", "detail": "Need order + edits -> list. Fixed -> tuple. Uniqueness/fast lookup -> set."},
            {"step": 2, "title": "Copy carefully", "detail": "Use a.copy() or a[:] to clone a list instead of aliasing b = a."},
        ],
        [
            {"step": "1", "variables": "set(a) = {1,2,3,4}", "condition": "deduplicate a", "output": "-", "note": "O(N)"},
            {"step": "2", "variables": "common = [3, 4]", "condition": "set(a) & set(b)", "output": "[3, 4]", "note": "Sorted output"},
        ],
        "[3, 4]",
        [
            {
                "mistake": "Modifying a list while iterating over it directly",
                "wrong_code": "for x in nums:\n    if x % 2 == 0: nums.remove(x)  # skips items!",
                "fix_code": "nums = [x for x in nums if x % 2 != 0]",
                "reason": "Removing elements shifts indices forward and causes elements to be skipped.",
            }
        ],
        [
            {"concept_a": "list", "concept_b": "set", "difference": "Ordered & allows duplicates (O(N) lookup) vs Unordered & unique (O(1) lookup)", "when_to_use": "Use set for membership tests and deduplication; use list when index/order matters."},
        ],
        [
            {"domain": "E-Commerce & Analytics", "use_case": "Tracking unique visitors with sets and ordered shopping carts with lists."},
        ],
        [
            {
                "question": "How do you create an empty set in Python?",
                "options": ["{}", "set()", "[]", "()"],
                "correct_index": 1,
                "explanation": "{} creates an empty dictionary; set() creates an empty set.",
            }
        ],
    ),
    # 6. Dictionaries
    _lesson(
        "dictionaries",
        1,
        "Dictionaries & Frequency Counting",
        "Map keys to values in O(1) average time, handle missing keys safely, and count frequencies.",
        "Intermediate",
        "Dictionaries are the single most useful data structure for solving interview and real-world Python problems.",
        "A `dict` stores key-value pairs backed by a hash table, enabling instant lookup, insertion, and updates by unique immutable keys.",
        [
            "Count occurrences of characters, words, or numbers cleanly.",
            "Group records or cache computed results.",
        ],
        [
            "Two-sum hash maps, anagram checks, and majority element problems.",
            "JSON payloads and configuration maps.",
        ],
        "freq = {}\nfor ch in text:\n    freq[ch] = freq.get(ch, 0) + 1",
        [
            {
                "title": "Character frequency counter",
                "code": "word = 'bloom'\nfreq = {}\nfor ch in word:\n    freq[ch] = freq.get(ch, 0) + 1\nprint(freq)",
                "output": "{'b': 1, 'l': 1, 'o': 2, 'm': 1}",
                "explanation": "freq.get(ch, 0) safely returns 0 if ch is not yet in freq.",
            }
        ],
        [
            {"step": 1, "title": "Use .get() for safe access", "detail": "Avoid KeyError when a key might be missing."},
            {"step": 2, "title": "Iterate with .items()", "detail": "for k, v in d.items(): gives both key and value directly."},
        ],
        [
            {"step": "1", "variables": "ch='b'", "condition": "freq.get('b',0)+1", "output": "-", "note": "{'b':1}"},
            {"step": "2", "variables": "ch='o' (2nd)", "condition": "freq.get('o',0)+1", "output": "{'b':1,'l':1,'o':2,'m':1}", "note": "Incremented to 2"},
        ],
        "{'b': 1, 'l': 1, 'o': 2, 'm': 1}",
        [
            {
                "mistake": "Accessing d[key] before checking if key exists",
                "wrong_code": "counts[x] += 1  # KeyError on first occurrence",
                "fix_code": "counts[x] = counts.get(x, 0) + 1",
                "reason": "Direct indexing raises KeyError if the key is absent.",
            }
        ],
        [
            {"concept_a": "d[k]", "concept_b": "d.get(k, default)", "difference": "Raises KeyError if missing vs returns default safely", "when_to_use": "Use .get() whenever key presence is uncertain."},
        ],
        [
            {"domain": "Caching & Indexing", "use_case": "Fast user lookup by ID and word frequency indexing."},
        ],
        [
            {
                "question": "Which method iterates over both keys and values of a dictionary `d`?",
                "options": ["d.keys()", "d.values()", "d.items()", "d.pairs()"],
                "correct_index": 2,
                "explanation": "d.items() yields (key, value) tuples.",
            }
        ],
    ),
    # 7. Functions and Recursion
    _lesson(
        "functions-and-recursion",
        1,
        "Functions, Scope & Recursion",
        "Break problems into reusable functions with parameters, *args/**kwargs, lambda, and recursive base cases.",
        "Intermediate",
        "Well-structured programs divide complex logic into small, testable functions.",
        "A function is a named, reusable block defined with `def` that accepts parameters and returns a result. Recursion occurs when a function solves a smaller version of itself until hitting a base case.",
        [
            "Eliminate duplicated logic and make code readable.",
            "Solve self-similar problems like factorials, Fibonacci, and tree traversal.",
        ],
        [
            "Modular helper functions, custom sort keys with `lambda`, and divide-and-conquer.",
        ],
        "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)",
        [
            {
                "title": "Recursive factorial",
                "code": "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\nprint(fact(5))",
                "output": "120",
                "explanation": "n=1 is the base case that stops recursion and unwinds the call stack.",
            }
        ],
        [
            {"step": 1, "title": "Define base case first", "detail": "Every recursive function needs a stopping condition."},
            {"step": 2, "title": "Move toward base case", "detail": "Each recursive call must shrink the problem (e.g., n - 1)."},
        ],
        [
            {"step": "1", "variables": "fact(3)", "condition": "3 > 1", "output": "-", "note": "Waits for 3 * fact(2)"},
            {"step": "2", "variables": "fact(1)", "condition": "1 <= 1", "output": "returns 1", "note": "Unwinds 2*1=2, 3*2=6"},
        ],
        "120",
        [
            {
                "mistake": "Missing or unreachable base case in recursion",
                "wrong_code": "def f(n): return n * f(n - 1)",
                "fix_code": "Add `if n <= 1: return 1` at the top.",
                "reason": "Without a base case, Python hits RecursionError.",
            }
        ],
        [
            {"concept_a": "return", "concept_b": "print", "difference": "Hands value back to caller vs displays text on screen", "when_to_use": "Functions should return values so callers can reuse them."},
        ],
        [
            {"domain": "Compilers & File Systems", "use_case": "Walking nested folders or parsing syntax trees recursively."},
        ],
        [
            {
                "question": "What happens if a recursive function has no base case?",
                "options": ["It returns None", "It raises RecursionError", "It loops 10 times", "SyntaxError"],
                "correct_index": 1,
                "explanation": "Infinite recursion exhausts the call stack and raises RecursionError.",
            }
        ],
    ),
    # 8. Advanced Python
    _lesson(
        "advanced-python",
        1,
        "Comprehensions, Generators, Exceptions & OOP",
        "Write idiomatic Python with comprehensions, lazy generators, try/except safety, and classes.",
        "Advanced",
        "Intermediate and production Python relies on clean abstractions: comprehensions, error handling, and Object-Oriented Programming.",
        "Comprehensions build collections concisely; generators yield items lazily one at a time; `try/except` handles runtime failures gracefully; OOP bundles data and behavior into classes.",
        [
            "Write expressive, memory-efficient Python code.",
            "Model real-world entities cleanly using inheritance and encapsulation.",
        ],
        [
            "Data transformation pipelines, custom exceptions, and reusable class hierarchies.",
        ],
        "squares = [x * x for x in range(1, 6) if x % 2 == 0]\nclass Account:\n    def __init__(self, balance=0):\n        self._balance = balance",
        [
            {
                "title": "Dictionary comprehension & exception guard",
                "code": "nums = [1, 2, 3]\nsq = {n: n**2 for n in nums}\nprint(sq)",
                "output": "{1: 1, 2: 4, 3: 9}",
                "explanation": "Builds a dictionary cleanly in one pass.",
            }
        ],
        [
            {"step": 1, "title": "Keep comprehensions readable", "detail": "Use at most 1-2 clauses; prefer a regular loop if complex."},
            {"step": 2, "title": "Catch specific exceptions", "detail": "Catch ValueError or ZeroDivisionError rather than bare except."},
        ],
        [
            {"step": "1", "variables": "n=1..3", "condition": "comprehension", "output": "{1: 1, 2: 4, 3: 9}", "note": "Maps each n to n**2"},
        ],
        "{1: 1, 2: 4, 3: 9}",
        [
            {
                "mistake": "Forgetting `self` as the first parameter in class methods",
                "wrong_code": "class Dog:\n    def bark(): print('Woof')",
                "fix_code": "class Dog:\n    def bark(self): print('Woof')",
                "reason": "Instance methods automatically pass the object reference as `self`.",
            }
        ],
        [
            {"concept_a": "List comprehension [...]", "concept_b": "Generator expression (...)", "difference": "Builds full list in memory vs yields items lazily on demand", "when_to_use": "Use generators for large streams or inside sum(...)/any(...)."},
        ],
        [
            {"domain": "Backend Engineering", "use_case": "Modeling domain entities with OOP and handling invalid requests with try/except."},
        ],
        [
            {
                "question": "Which keyword turns a Python function into a lazy generator?",
                "options": ["return", "yield", "async", "lambda"],
                "correct_index": 1,
                "explanation": "`yield` produces one value at a time and pauses function state.",
            }
        ],
    ),
    # 9. Searching and Sorting
    _lesson(
        "searching-and-sorting",
        1,
        "Complexity, Binary Search & Sorting",
        "Analyze Big-O time/space complexity and implement binary search and classic sorting algorithms.",
        "Advanced",
        "Correct code is step one; fast code that scales to large inputs requires choosing the right algorithm.",
        "Time complexity measures how steps grow with input size `n`. Binary search cuts a sorted search space in half every step (`O(log n)`), while merge sort guarantees `O(n log n)` sorting.",
        [
            "Find targets in sorted arrays in milliseconds instead of linear scans.",
            "Understand trade-offs between O(n^2) simple sorts and O(n log n) divide-and-conquer sorts.",
        ],
        [
            "Searching sorted IDs, finding lower/upper bounds, and ordering datasets.",
        ],
        "lo, hi = 0, len(arr) - 1\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if arr[mid] == target:\n        return mid\n    elif arr[mid] < target:\n        lo = mid + 1\n    else:\n        hi = mid - 1",
        [
            {
                "title": "Binary Search on a sorted list",
                "code": "arr = [2, 5, 8, 12, 16, 23]\nlo, hi, target = 0, len(arr)-1, 16\nans = -1\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if arr[mid] == target:\n        ans = mid\n        break\n    elif arr[mid] < target:\n        lo = mid + 1\n    else:\n        hi = mid - 1\nprint(ans)",
                "output": "4",
                "explanation": "Checks middle index 2 (8 < 16), moves lo to 3, checks index 4 (16 == 16).",
            }
        ],
        [
            {"step": 1, "title": "Verify sorted precondition", "detail": "Binary search ONLY works when the array or predicate is monotonic/sorted."},
            {"step": 2, "title": "Update lo or hi strictly", "detail": "Move lo = mid + 1 or hi = mid - 1 so the window always shrinks."},
        ],
        [
            {"step": "1", "variables": "lo=0, hi=5, mid=2", "condition": "arr[2]=8 < 16", "output": "-", "note": "lo becomes 3"},
            {"step": "2", "variables": "lo=3, hi=5, mid=4", "condition": "arr[4]=16 == 16", "output": "4", "note": "Found at index 4"},
        ],
        "4",
        [
            {
                "mistake": "Running binary search on an unsorted list",
                "wrong_code": "binary_search([10, 2, 8], 2)",
                "fix_code": "Sort first or use linear search if unsorted.",
                "reason": "Halving only discards the right half safely when elements are sorted.",
            }
        ],
        [
            {"concept_a": "Linear Search O(n)", "concept_b": "Binary Search O(log n)", "difference": "Works on any list vs requires sorted data", "when_to_use": "Use binary search whenever data is sorted or searched repeatedly."},
        ],
        [
            {"domain": "Databases & Search Engines", "use_case": "B-Tree index lookups and sorted log timestamp queries."},
        ],
        [
            {
                "question": "At most how many comparisons does binary search need on a sorted array of 1,024 elements?",
                "options": ["512", "100", "11", "1024"],
                "correct_index": 2,
                "explanation": "log2(1024) = 10, so around 10-11 comparisons suffice.",
            }
        ],
    ),
    # 10. DSA Problem Solving
    _lesson(
        "dsa-problem-solving",
        1,
        "DSA Patterns: Two Pointers, Sliding Window, Stacks & Graphs",
        "Recognize core algorithmic patterns to solve interview and competitive coding problems systematically.",
        "Advanced",
        "Most DSA problems aren't solved from scratch—they map to a handful of reusable thinking patterns.",
        "Algorithmic patterns such as Two Pointers, Sliding Window, Hashing, Monotonic Stacks, Queues/BFS, and DFS/Backtracking turn O(n^2) brute-force ideas into clean O(n) or O(V+E) solutions.",
        [
            "Spot which data structure fits a constraint in seconds.",
            "Eliminate redundant nested loops using windows, stacks, or hash maps.",
        ],
        [
            "Subarray sum problems, balanced brackets, shortest path in unweighted graphs, and tree traversals.",
        ],
        "# Sliding window template\nleft = 0\nfor right in range(len(nums)):\n    add(nums[right])\n    while window_invalid():\n        remove(nums[left])\n        left += 1",
        [
            {
                "title": "Balanced parentheses with a Stack",
                "code": "s = '({[]})'\npairs = {')': '(', ']': '[', '}': '{'}\nstack = []\nok = True\nfor ch in s:\n    if ch in '([{':\n        stack.append(ch)\n    elif not stack or stack.pop() != pairs[ch]:\n        ok = False\n        break\nprint(ok and not stack)",
                "output": "True",
                "explanation": "LIFO stack matches each closing bracket with the most recent opening bracket.",
            }
        ],
        [
            {"step": 1, "title": "Identify input constraints", "detail": "n <= 10^5 implies O(n) or O(n log n); n <= 20 allows backtracking."},
            {"step": 2, "title": "Pick pattern", "detail": "Contiguous subarray -> Sliding Window; Pairs in sorted array -> Two Pointers; Nearest greater/matching -> Stack."},
        ],
        [
            {"step": "1", "variables": "stack=['(','{','[']", "condition": "read '(', '{', '['", "output": "-", "note": "Pushed openers"},
            {"step": "2", "variables": "stack=[]", "condition": "pop & match ']', '}', ')'", "output": "True", "note": "All matched cleanly"},
        ],
        "True",
        [
            {
                "mistake": "Using list.pop(0) as a Queue in large BFS problems",
                "wrong_code": "queue.pop(0)  # O(n) per pop!",
                "fix_code": "from collections import deque\nqueue = deque()\nqueue.popleft()  # O(1)",
                "reason": "Popping index 0 of a Python list shifts all elements and causes Time Limit Exceeded.",
            }
        ],
        [
            {"concept_a": "Stack (LIFO)", "concept_b": "Queue (FIFO)", "difference": "Last-In First-Out (DFS, brackets) vs First-In First-Out (BFS, level order)", "when_to_use": "Use Stack for nested/undo logic and deque Queue for shortest-path BFS."},
        ],
        [
            {"domain": "Maps, Compilers & Social Networks", "use_case": "BFS shortest routes, bracket parsing, and dependency resolution."},
        ],
        [
            {
                "question": "Which data structure from `collections` gives O(1) pops from the front for BFS?",
                "options": ["list", "deque", "set", "tuple"],
                "correct_index": 1,
                "explanation": "collections.deque supports O(1) append() and popleft().",
            }
        ],
    ),
]
