"""Detailed educator-grade content for all 18 sections across every Python topic lesson."""

THEORY_ENRICHMENT = {
    ("python-fundamentals", 1): {
        "how_it_works": "In CPython, every value is an object on the heap with a type tag and reference count. Variables are names bound to object references in a namespace dictionary—assigning `x = 10` creates a reference to the `int` object `10`.",
        "subtopics": [
            {"title": "Dynamic Typing & References", "summary": "Variables hold references to objects, so a name can be rebound to another type at runtime.", "code": "val = 42       # int\nval = 'Logic'  # now str"},
            {"title": "Standard Input & Output", "summary": "`input()` reads one line of text from stdin; `print()` formats values to stdout with `sep` and `end`.", "code": "name = input().strip()\nprint('Hi', name, sep=': ')"},
            {"title": "Explicit Type Conversion", "summary": "Use `int()`, `float()`, `str()`, and `bool()` to convert strings into usable numeric values.", "code": "age = int('19')\nprice = float('49.5')"},
        ],
        "types_classifications": [
            {"type": "int", "description": "Arbitrary-precision signed integers (no overflow limit).", "example": "count = -42"},
            {"type": "float", "description": "64-bit IEEE-754 floating-point numbers.", "example": "pi = 3.14159"},
            {"type": "str", "description": "Immutable Unicode text sequences.", "example": "msg = 'LogicBloom'"},
            {"type": "bool", "description": "Boolean truth values `True` or `False` (subclass of `int`).", "example": "passed = True"},
        ],
        "line_by_line": [
            {"line": "name = input().strip()", "explanation": "Reads a line of input as a string and removes leading/trailing whitespace."},
            {"line": "age = int(input())", "explanation": "Reads the next line and converts it from text into an integer."},
            {"line": "score = float(input())", "explanation": "Converts decimal text input into a floating-point number."},
            {"line": "print(f\"{name} scored {score:.1f}\")", "explanation": "Uses an f-string to format `score` to 1 decimal place cleanly."},
        ],
        "intermediate_examples": [
            {"title": "Parse space-separated integers on one line", "code": "a, b, c = map(int, input().split())\nprint(a + b + c)", "output": "60", "explanation": "`split()` breaks whitespace-delimited tokens and `map(int, ...)` casts each token."},
        ],
        "advanced_examples": [
            {"title": "Zero-padded time formatting from total seconds", "code": "s = 3665\nh, rem = divmod(s, 3600)\nm, sec = divmod(rem, 60)\nprint(f'{h:02d}:{m:02d}:{sec:02d}')", "output": "01:01:05", "explanation": "`divmod()` computes quotient and remainder in one step; `:02d` pads to 2 digits."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "ValueError", "trigger": "int('12.5') or int('abc')", "message": "invalid literal for int() with base 10", "fix": "Use `float()` for decimal strings or validate input before casting."},
            {"error_type": "TypeError", "trigger": "'Score: ' + 95", "message": "can only concatenate str (not 'int') to str", "fix": "Use `f'Score: {95}'` or `str(95)`."},
        ],
        "interview_questions": [
            {"question": "Why does Python say variables are 'names bound to objects' rather than typed boxes?", "answer": "In Python, types live on objects in memory, not on variable names; `a = b` makes both names point to the same object."},
            {"question": "What is the difference between `is` and `==`?", "answer": "`==` checks value equality, whereas `is` checks whether two names refer to the exact same object in memory."},
        ],
    },
    ("python-fundamentals", 2): {
        "how_it_works": "Python compiles expressions into bytecode instructions following operator precedence (`**` > unary `+/-` > `* / // %` > `+ -` > comparisons > `not` > `and` > `or`) and evaluates `and`/`or` with short-circuiting.",
        "subtopics": [
            {"title": "Arithmetic & Modulo Operators", "summary": "`//` gives floored integer quotient, `%` gives remainder, and `**` computes powers.", "code": "print(17 // 5, 17 % 5, 2 ** 4)"},
            {"title": "Chained Comparisons", "summary": "Python lets you write `10 <= x <= 20` directly without repeating `x`.", "code": "in_range = 1 <= score <= 100"},
        ],
        "types_classifications": [
            {"type": "Arithmetic", "description": "`+`, `-`, `*`, `/`, `//`, `%`, `**`", "example": "10 % 3 == 1"},
            {"type": "Comparison", "description": "`==`, `!=`, `<`, `<=`, `>`, `>=`", "example": "a != b"},
            {"type": "Logical", "description": "`and`, `or`, `not` (short-circuiting)", "example": "x > 0 and x < 10"},
            {"type": "Bitwise", "description": "`&`, `|`, `^`, `~`, `<<`, `>>`", "example": "n & 1"},
        ],
        "line_by_line": [
            {"line": "diff = abs(a - b)", "explanation": "Computes non-negative distance between `a` and `b`."},
            {"line": "rem = a % b", "explanation": "Finds remainder after dividing `a` by `b`."},
            {"line": "power = a ** 2", "explanation": "Raises `a` to the power 2 using exponentiation."},
            {"line": "biggest = max(a, b, c)", "explanation": "Calls built-in `max()` across all three arguments."},
        ],
        "intermediate_examples": [
            {"title": "O(1) arithmetic progression sum", "code": "a, d, n = 2, 3, 4\ns = n * (2 * a + (n - 1) * d) // 2\nprint(s)", "output": "26", "explanation": "Uses integer floor division `// 2` to keep the result an exact `int`."},
        ],
        "advanced_examples": [
            {"title": "Bitwise power-of-two & parity check", "code": "n = 16\nprint('Even' if (n & 1) == 0 else 'Odd', 'Yes' if n > 0 and (n & (n - 1)) == 0 else 'No')", "output": "Even Yes", "explanation": "A power of two has exactly one set bit, so `n & (n - 1)` equals 0."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "ZeroDivisionError", "trigger": "10 / 0 or 10 % 0", "message": "division by zero", "fix": "Always check `divisor != 0` before dividing or taking modulo."},
            {"error_type": "SyntaxError", "trigger": "if x = 5:", "message": "invalid syntax", "fix": "Use `==` for equality comparison; `=` is for assignment."},
        ],
        "interview_questions": [
            {"question": "Why does `-7 // 2` evaluate to `-4` in Python instead of `-3`?", "answer": "Python's `//` performs floor division (rounding toward negative infinity), so `-3.5` floors to `-4`."},
        ],
    },
    ("conditional-statements", 1): {
        "how_it_works": "At runtime, Python evaluates each condition top-to-bottom and executes only the first matching indented block, jumping immediately past all remaining `elif`/`else` branches via conditional bytecode jumps.",
        "subtopics": [
            {"title": "Single & Two-Way Branching", "summary": "`if` runs optionally; `if-else` guarantees one of two mutually exclusive paths runs.", "code": "if n % 2 == 0:\n    print('Even')\nelse:\n    print('Odd')"},
            {"title": "Multi-Branch & Nested Logic", "summary": "Chain `elif` for flat ranges and nest `if` when a second check depends on the first.", "code": "if age >= 18:\n    if has_id:\n        print('Allowed')"},
        ],
        "types_classifications": [
            {"type": "Simple if", "description": "Executes a block only when condition is truthy.", "example": "if x > 0: total += x"},
            {"type": "if-elif-else", "description": "Selects exactly one branch among many ordered rules.", "example": "if m>=90: 'A' elif m>=80: 'B' else: 'C'"},
            {"type": "Ternary Expression", "description": "Inline conditional value expression.", "example": "label = 'Even' if n % 2 == 0 else 'Odd'"},
        ],
        "line_by_line": [
            {"line": "if condition_1:", "explanation": "Evaluates `condition_1`; if True, enters indented block and skips rest."},
            {"line": "elif condition_2:", "explanation": "Tested only when all prior conditions were False."},
            {"line": "else:", "explanation": "Default fallback executed when every preceding condition is False."},
        ],
        "intermediate_examples": [
            {"title": "Leap year rule with compound logic", "code": "y = 2024\nis_leap = (y % 400 == 0) or (y % 4 == 0 and y % 100 != 0)\nprint('Leap Year' if is_leap else 'Not Leap Year')", "output": "Leap Year", "explanation": "Centuries must be divisible by 400; non-centuries by 4."},
        ],
        "advanced_examples": [
            {"title": "Interval overlap check", "code": "l1, r1, l2, r2 = 1, 5, 5, 8\nprint('Overlap' if max(l1, l2) <= min(r1, r2) else 'Disjoint')", "output": "Overlap", "explanation": "Two closed intervals overlap iff the max of starts <= min of ends."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "IndentationError", "trigger": "Forgetting 4-space indent after `if:`", "message": "expected an indented block", "fix": "Consistently indent every block under `: ` with 4 spaces."},
        ],
        "interview_questions": [
            {"question": "What values are considered Falsy in Python conditionals?", "answer": "`False`, `None`, `0`, `0.0`, `''`, `[]`, `{}`, `set()`, `()` — any empty container or zero."},
        ],
    },
    ("loops-and-patterns", 1): {
        "how_it_works": "A `for` loop calls `iter()` on the sequence and pulls elements via `next()` until `StopIteration`. `range()` is a lazy arithmetic sequence object using O(1) memory regardless of size.",
        "subtopics": [
            {"title": "Counted Loops with range()", "summary": "`range(start, stop, step)` stops before `stop`.", "code": "for i in range(1, 6):\n    print(i, end=' ')"},
            {"title": "Loop Control: break, continue, pass", "summary": "`break` exits the loop immediately, `continue` jumps to next iteration, `pass` is a no-op placeholder.", "code": "for x in nums:\n    if x == 0: break"},
        ],
        "types_classifications": [
            {"type": "for loop", "description": "Iterates over known sequences or `range()`.", "example": "for ch in 'Python': ..."},
            {"type": "while loop", "description": "Repeats while a boolean condition stays True.", "example": "while n > 0: n //= 10"},
            {"type": "for-else", "description": "`else` runs only if the loop finished without hitting `break`.", "example": "for d in range(2, n): ..."},
        ],
        "line_by_line": [
            {"line": "for i in range(start, stop, step):", "explanation": "Binds `i` to each number from `start` up to (excluding) `stop`."},
            {"line": "if skip_cond: continue", "explanation": "Skips the remaining body for this iteration and advances `i`."},
            {"line": "if stop_cond: break", "explanation": "Terminates the loop immediately without running remaining iterations."},
        ],
        "intermediate_examples": [
            {"title": "Euclidean GCD loop", "code": "a, b = 48, 18\nwhile b:\n    a, b = b, a % b\nprint(a)", "output": "6", "explanation": "Replaces `(a, b)` with `(b, a % b)` until remainder `b` hits 0."},
        ],
        "advanced_examples": [
            {"title": "Trailing zeros in N! without computing N!", "code": "n, zeros = 100, 0\nwhile n >= 5:\n    n //= 5\n    zeros += n\nprint(zeros)", "output": "24", "explanation": "Counts factors of 5 (`5, 25, 125...`) in O(log_5 N) steps."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "Infinite Loop (TLE)", "trigger": "Forgetting `n //= 10` inside `while n > 0:`", "message": "Time Limit Exceeded", "fix": "Ensure every branch inside `while` moves closer to the termination condition."},
        ],
        "interview_questions": [
            {"question": "Why does `range(10**9)` not run out of memory?", "answer": "`range` is a lazy sequence object storing only `start`, `stop`, and `step`, computing values on demand in O(1) space."},
        ],
    },
    ("loops-and-patterns", 2): {
        "how_it_works": "Each iteration of the outer loop resets and runs the entire inner loop from start to finish, yielding total inner iterations equal to `outer_count * inner_count`.",
        "subtopics": [
            {"title": "Row-Column Pattern Formulas", "summary": "Map outer index `i` to row number and inner index `j` to spaces/symbols.", "code": "for i in range(1, n + 1):\n    print(' ' * (n - i) + '*' * (2 * i - 1))"},
        ],
        "types_classifications": [
            {"type": "Rectangular Grid", "description": "Independent inner bounds `for j in range(m)`.", "example": "N x M matrix"},
            {"type": "Triangular Pattern", "description": "Inner bound depends on outer index `i`.", "example": "for j in range(i + 1)"},
        ],
        "line_by_line": [
            {"line": "for i in range(n):", "explanation": "Controls row index from 0 to n - 1."},
            {"line": "for j in range(m):", "explanation": "Runs `m` times for each single row `i`."},
            {"line": "print('*', end=' ')", "explanation": "Prints star without newline so columns stay on one row."},
            {"line": "print()", "explanation": "Moves cursor to the next line after finishing row `i`."},
        ],
        "intermediate_examples": [
            {"title": "Hollow N x N border square", "code": "n = 4\nfor r in range(n):\n    for c in range(n):\n        print('*' if r in (0, n-1) or c in (0, n-1) else ' ', end='')\n    print()", "output": "****\n*  *\n*  *\n****", "explanation": "Prints `*` only on border rows or border columns."},
        ],
        "advanced_examples": [
            {"title": "Concentric spiral number square", "code": "n = 3; size = 2 * n - 1\nfor r in range(size):\n    print(' '.join(str(n - min(r, c, size-1-r, size-1-c)) for c in range(size)))", "output": "3 3 3 3 3\n3 2 2 2 3\n3 2 1 2 3\n3 2 2 2 3\n3 3 3 3 3", "explanation": "Cell value equals `n` minus minimum distance to any of the four borders."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "Variable Shadowing", "trigger": "Using `for i in range(n): for i in range(m):`", "message": "Incorrect pattern/bounds", "fix": "Use distinct loop variable names like `i` and `j` (or `r` and `c`)."},
        ],
        "interview_questions": [
            {"question": "What is the time complexity of comparing all pairs `(i, j)` with `j > i`?", "answer": "The inner loop runs `(n-1) + (n-2) + ... + 1 = n(n-1)/2` times, which is O(N^2)."},
        ],
    },
    ("strings", 1): {
        "how_it_works": "Python 3 strings (`str`) are immutable arrays of Unicode code points stored compactly (1, 2, or 4 bytes per char depending on max code point). Any modification allocates a new string.",
        "subtopics": [
            {"title": "Indexing & Slicing", "summary": "Positive indices start at 0, negative at -1; `s[start:stop:step]` extracts substrings.", "code": "s = 'LogicBloom'\nprint(s[:5], s[::-1])"},
            {"title": "Splitting & Joining", "summary": "Use `'sep'.join(parts)` instead of `+=` inside loops for O(N) string building.", "code": "words = 'Think  Code  Grow'.split()\nprint('-'.join(words))"},
        ],
        "types_classifications": [
            {"type": "Inspection", "description": "`isalpha()`, `isdigit()`, `isalnum()`, `isupper()`, `startswith()`", "example": "'42'.isdigit() -> True"},
            {"type": "Transformation", "description": "`lower()`, `upper()`, `strip()`, `replace()`", "example": "' hi '.strip() -> 'hi'"},
            {"type": "Tokenization", "description": "`split()`, `splitlines()`, `join()`", "example": "','.join(['a','b'])"},
        ],
        "line_by_line": [
            {"line": "s[start:stop:step]", "explanation": "Creates a slice from `start` up to `stop` stepping by `step`."},
            {"line": "s.strip()", "explanation": "Returns copy without leading/trailing whitespace."},
            {"line": "s.split()", "explanation": "Splits on arbitrary whitespace runs into a list of words."},
            {"line": "' '.join(words)", "explanation": "Joins all strings in `words` with a single space in O(N)."},
        ],
        "intermediate_examples": [
            {"title": "Alphanumeric palindrome ignoring case", "code": "s = 'A man, a plan, a canal: Panama'\nclean = [c.lower() for c in s if c.isalnum()]\nprint(clean == clean[::-1])", "output": "True", "explanation": "Filters only letters/digits before checking symmetry."},
        ],
        "advanced_examples": [
            {"title": "Longest substring without repeating chars", "code": "s = 'abcabcbb'\nseen, left, best = {}, 0, 0\nfor right, ch in enumerate(s):\n    if ch in seen and seen[ch] >= left:\n        left = seen[ch] + 1\n    seen[ch] = right\n    best = max(best, right - left + 1)\nprint(best)", "output": "3", "explanation": "Sliding window jumps `left` past duplicate's previous index in O(N)."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "TypeError", "trigger": "s[0] = 'X'", "message": "'str' object does not support item assignment", "fix": "Convert to `list(s)` if mutating characters, or build a new string."},
            {"error_type": "IndexError", "trigger": "s[len(s)]", "message": "string index out of range", "fix": "Valid positive indices run from `0` to `len(s) - 1`."},
        ],
        "interview_questions": [
            {"question": "Why is repeatedly doing `res += ch` in a loop slow for large strings?", "answer": "Because strings are immutable, repeated concatenation can copy growing buffers; collecting into a list and calling `''.join()` is O(N)."},
        ],
    },
    ("lists-tuples-sets", 1): {
        "how_it_works": "A Python `list` is a dynamic array of object pointers (over-allocated for O(1) amortized `append`). A `tuple` is a fixed-size pointer array. A `set` is an open-addressing hash table giving O(1) average lookup.",
        "subtopics": [
            {"title": "Lists & Slicing", "summary": "Ordered, mutable sequences supporting `append`, `pop`, `extend`, `sort`, and slicing.", "code": "arr = [3, 1, 4]\narr.append(2); arr.sort()"},
            {"title": "Tuples & Unpacking", "summary": "Immutable sequences usable as dictionary keys and for clean multi-return unpacking.", "code": "pt = (3, 4)\nx, y = pt"},
            {"title": "Sets & Algebra", "summary": "Fast deduplication and `|` (union), `&` (intersection), `-` (difference), `^` (symmetric diff).", "code": "print({1, 2, 3} & {2, 3, 4})"},
        ],
        "types_classifications": [
            {"type": "list [...]", "description": "Ordered, mutable, allows duplicates; O(1) index access.", "example": "[1, 2, 2, 3]"},
            {"type": "tuple (...)", "description": "Ordered, immutable, hashable if elements are hashable.", "example": "(10, 20)"},
            {"type": "set {...}", "description": "Unordered, mutable, unique hashable items; O(1) `in`.", "example": "{1, 2, 3}"},
        ],
        "line_by_line": [
            {"line": "nums = [1, 2, 3]", "explanation": "Allocates a mutable list of 3 integers."},
            {"line": "nums.append(4)", "explanation": "Adds `4` to the tail in O(1) amortized time."},
            {"line": "pair = (10, 20)", "explanation": "Creates an immutable 2-element tuple."},
            {"line": "unique_vals = set(nums)", "explanation": "Hashes every element into a set, removing duplicates."},
        ],
        "intermediate_examples": [
            {"title": "Move zeros to end preserving order", "code": "nums = [0, 1, 0, 3, 12]\nw = 0\nfor x in nums:\n    if x != 0:\n        nums[w] = x; w += 1\nwhile w < len(nums):\n    nums[w] = 0; w += 1\nprint(nums)", "output": "[1, 3, 12, 0, 0]", "explanation": "In-place two-pointer compaction in O(N) time and O(1) extra space."},
        ],
        "advanced_examples": [
            {"title": "Kadane's Maximum Subarray Sum", "code": "nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]\ncur = best = nums[0]\nfor x in nums[1:]:\n    cur = max(x, cur + x)\n    best = max(best, cur)\nprint(best)", "output": "6", "explanation": "At each element, either extend current subarray or start fresh at `x`."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "TypeError", "trigger": "{[1, 2]}", "message": "unhashable type: 'list'", "fix": "Lists are mutable so they cannot be set elements or dict keys—use a `tuple` instead."},
        ],
        "interview_questions": [
            {"question": "Why is `b = a[:]` different from `b = a` for lists?", "answer": "`b = a` creates an alias pointing to the exact same list object, whereas `b = a[:]` creates a shallow copy."},
        ],
    },
    ("dictionaries", 1): {
        "how_it_works": "Python dicts (3.7+) use a compact open-addressing hash table that preserves insertion order while providing O(1) average lookup, insert, and delete by hashing immutable keys.",
        "subtopics": [
            {"title": "Safe Access & Updates", "summary": "Use `d.get(k, default)` or `d.setdefault(k, [])` to avoid `KeyError`.", "code": "freq[ch] = freq.get(ch, 0) + 1"},
            {"title": "Hash Map Complement Lookup", "summary": "Solve Two Sum & Prefix Sum Subarray problems in O(N) by storing seen values/sums.", "code": "if target - x in seen: ..."},
        ],
        "types_classifications": [
            {"type": "dict", "description": "Standard insertion-ordered key-value mapping.", "example": "{'a': 1}"},
            {"type": "defaultdict", "description": "Auto-initializes missing keys via a factory (`int`, `list`).", "example": "defaultdict(list)"},
            {"type": "Counter", "description": "Specialized dict subclass for frequency counting.", "example": "Counter('bloom')"},
        ],
        "line_by_line": [
            {"line": "freq = {}", "explanation": "Initializes an empty dictionary (not a set!)."},
            {"line": "for ch in text:", "explanation": "Visits each character left-to-right."},
            {"line": "freq[ch] = freq.get(ch, 0) + 1", "explanation": "Fetches existing count or 0, adds 1, and stores it back."},
        ],
        "intermediate_examples": [
            {"title": "Two Sum in O(N)", "code": "nums, target = [2, 7, 11, 15], 9\nseen = {}\nfor i, x in enumerate(nums):\n    if target - x in seen:\n        print(seen[target - x], i); break\n    seen[x] = i", "output": "0 1", "explanation": "Checks complement before inserting current index."},
        ],
        "advanced_examples": [
            {"title": "Prefix Sum Equals K count", "code": "nums, k = [1, 1, 1], 2\npref, ans, counts = 0, 0, {0: 1}\nfor x in nums:\n    pref += x\n    ans += counts.get(pref - k, 0)\n    counts[pref] = counts.get(pref, 0) + 1\nprint(ans)", "output": "2", "explanation": "Tracks how many prior prefix sums equal `pref - k`."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "KeyError", "trigger": "d['missing']", "message": "KeyError: 'missing'", "fix": "Use `d.get('missing')` or check `if 'missing' in d:` first."},
        ],
        "interview_questions": [
            {"question": "What types are valid as Python dictionary keys?", "answer": "Any hashable (immutable) object such as `int`, `float`, `str`, `tuple` of immutables; mutable types like `list` or `dict` raise `TypeError`."},
        ],
    },
    ("functions-and-recursion", 1): {
        "how_it_works": "Each function call pushes a new stack frame holding local variables and return address onto Python's call stack (default limit ~1000 frames). Recursion unwinds frames back up once the base case returns.",
        "subtopics": [
            {"title": "Parameters, *args, **kwargs", "summary": "Accept positional, default, variable positional (`*args`), and keyword (`**kwargs`) parameters.", "code": "def f(a, b=1, *args, **kwargs): ..."},
            {"title": "LEGB Scope & Closures", "summary": "Python resolves names in Local -> Enclosing -> Global -> Built-in order.", "code": "def outer(k): return lambda x: x * k"},
            {"title": "Recursion & Memoization", "summary": "Cache repeated subproblems with `@lru_cache` or a dict to turn exponential trees into linear/polynomial time.", "code": "from functools import lru_cache"},
        ],
        "types_classifications": [
            {"type": "Standard def", "description": "Named reusable function block.", "example": "def add(a, b): return a + b"},
            {"type": "Lambda", "description": "Single-expression anonymous function.", "example": "key=lambda x: x[1]"},
            {"type": "Recursive", "description": "Function calling itself toward a base case.", "example": "fact(n - 1)"},
        ],
        "line_by_line": [
            {"line": "def factorial(n):", "explanation": "Defines function `factorial` taking parameter `n`."},
            {"line": "if n <= 1: return 1", "explanation": "Base case stopping recursion cleanly."},
            {"line": "return n * factorial(n - 1)", "explanation": "Recursive step combining `n` with the smaller subproblem."},
        ],
        "intermediate_examples": [
            {"title": "Memoized Fibonacci", "code": "from functools import lru_cache\n@lru_cache(maxsize=None)\ndef fib(n):\n    return n if n < 2 else fib(n-1) + fib(n-2)\nprint(fib(10))", "output": "55", "explanation": "Caches each `fib(k)` once so `fib(40)` finishes in microseconds."},
        ],
        "advanced_examples": [
            {"title": "Backtracking balanced parentheses", "code": "def gen(n, o=0, c=0, cur='', out=None):\n    if out is None: out = []\n    if len(cur) == 2*n: out.append(cur); return out\n    if o < n: gen(n, o+1, c, cur+'(', out)\n    if c < o: gen(n, o, c+1, cur+')', out)\n    return out\nprint(gen(2))", "output": "['(())', '()()']", "explanation": "Prunes invalid prefixes immediately by ensuring `c < o`."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "RecursionError", "trigger": "Missing base case or not shrinking `n`", "message": "maximum recursion depth exceeded", "fix": "Verify the base case is reachable from every recursive call."},
            {"error_type": "Mutable Default Pitfall", "trigger": "def f(arr=[]): arr.append(1)", "message": "Shared list across calls!", "fix": "Always use `arr=None` and initialize `if arr is None: arr = []` inside the function."},
        ],
        "interview_questions": [
            {"question": "Why should you avoid mutable objects like `[]` or `{}` as default parameter values?", "answer": "Default arguments are evaluated once at function definition time, so all calls without that argument share and mutate the same object."},
        ],
    },
    ("advanced-python", 1): {
        "how_it_works": "Generators compile into stateful frame objects that suspend on `yield` and resume on `next()`. Classes store instance attributes in `__dict__` and resolve methods via MRO (Method Resolution Order).",
        "subtopics": [
            {"title": "Comprehensions & Generators", "summary": "Build collections concisely or stream values lazily with `yield`.", "code": "gen = (x*x for x in range(1000))"},
            {"title": "Exceptions & Context Managers", "summary": "Guard risky code with `try/except/finally` and deterministic cleanup via `with`.", "code": "try: x = int(s)\nexcept ValueError: x = 0"},
            {"title": "OOP Principles", "summary": "Encapsulation, Inheritance (`super()`), Polymorphism, and `@property` / `@dataclass`.", "code": "class Circle(Shape): ..."},
        ],
        "types_classifications": [
            {"type": "List/Dict Comp", "description": "Eagerly builds full collection in memory.", "example": "{x: x*x for x in nums}"},
            {"type": "Generator", "description": "Produces one value at a time lazily via `yield`.", "example": "def stream(): yield x"},
            {"type": "OOP Class", "description": "Bundles state and methods with dunder protocols.", "example": "__init__, __add__"},
        ],
        "line_by_line": [
            {"line": "squares = [x * x for x in range(1, 6) if x % 2 == 0]", "explanation": "Filters even numbers and computes squares in one readable comprehension."},
            {"line": "class Account:", "explanation": "Defines a custom blueprint `Account`."},
            {"line": "def __init__(self, balance=0):", "explanation": "Constructor initializing per-instance state."},
            {"line": "self._balance = balance", "explanation": "Leading underscore signals internal/encapsulated attribute."},
        ],
        "intermediate_examples": [
            {"title": "Operator overloading with Vector2D", "code": "class Vector2D:\n    def __init__(self, x, y): self.x, self.y = x, y\n    def __add__(self, o): return Vector2D(self.x + o.x, self.y + o.y)\nv = Vector2D(2, 3) + Vector2D(4, -1)\nprint(v.x, v.y)", "output": "6 2", "explanation": "`__add__` lets custom objects use `+` naturally."},
        ],
        "advanced_examples": [
            {"title": "Recursive flattening with yield from", "code": "def deep_flatten(xs):\n    for x in xs:\n        if isinstance(x, list): yield from deep_flatten(x)\n        else: yield x\nprint(list(deep_flatten([1, [2, [3, 4]]])))", "output": "[1, 2, 3, 4]", "explanation": "`yield from` delegates lazily to nested sub-generators."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "StopIteration", "trigger": "Calling `next(gen)` after generator is exhausted", "message": "StopIteration raised", "fix": "Use `for` loops or `next(gen, default)` to handle exhaustion cleanly."},
        ],
        "interview_questions": [
            {"question": "What is the difference between an Iterable and an Iterator?", "answer": "An Iterable implements `__iter__()` returning an iterator; an Iterator implements both `__iter__()` (returning `self`) and `__next__()`."},
        ],
    },
    ("searching-and-sorting", 1): {
        "how_it_works": "Binary search halves the candidate interval every comparison (`N -> N/2 -> ... -> 1`), taking at most `ceil(log2(N))` steps. Merge sort splits into halves and merges sorted runs in `O(N log N)` worst-case time.",
        "subtopics": [
            {"title": "Asymptotic Complexity", "summary": "Evaluate worst-case growth: O(1), O(log N), O(N), O(N log N), O(N^2).", "code": "# N=10^5 -> O(N log N) passes easily"},
            {"title": "Binary Search on Answer", "summary": "Whenever feasibility `ok(mid)` is monotonic (False...False, True...True), binary search the minimum feasible answer.", "code": "if ok(mid): ans = mid; hi = mid - 1"},
            {"title": "Divide & Conquer Sorting", "summary": "Merge Sort guarantees O(N log N) stability; QuickSort averages O(N log N) in-place.", "code": "sorted_arr = merge(left, right)"},
        ],
        "types_classifications": [
            {"type": "Linear Search", "description": "O(N) time, O(1) space; works on unsorted data.", "example": "for i, x in enumerate(a)"},
            {"type": "Binary Search", "description": "O(log N) time; requires sorted/monotonic space.", "example": "lo, hi = 0, len(a)-1"},
            {"type": "Simple Sorts", "description": "Bubble, Selection, Insertion — O(N^2) worst case.", "example": "Insertion sort O(N) on nearly-sorted"},
            {"type": "Fast Sorts", "description": "Merge Sort, Timsort — O(N log N).", "example": "Python's sorted() uses Timsort"},
        ],
        "line_by_line": [
            {"line": "lo, hi = 0, len(arr) - 1", "explanation": "Initializes inclusive search bounds."},
            {"line": "mid = (lo + hi) // 2", "explanation": "Picks the middle index to halve the search space."},
            {"line": "if arr[mid] == target: return mid", "explanation": "Target found; return 0-based index immediately."},
            {"line": "elif arr[mid] < target: lo = mid + 1", "explanation": "Discard left half including `mid`."},
            {"line": "else: hi = mid - 1", "explanation": "Discard right half including `mid`."},
        ],
        "intermediate_examples": [
            {"title": "Search in rotated sorted array", "code": "a, t = [4,5,6,7,0,1,2], 0\nlo, hi, ans = 0, len(a)-1, -1\nwhile lo <= hi:\n    m = (lo+hi)//2\n    if a[m] == t: ans = m; break\n    if a[lo] <= a[m]:\n        if a[lo] <= t < a[m]: hi = m - 1\n        else: lo = m + 1\n    else:\n        if a[m] < t <= a[hi]: lo = m + 1\n        else: hi = m - 1\nprint(ans)", "output": "4", "explanation": "Checks which half is strictly sorted before deciding which side to keep."},
        ],
        "advanced_examples": [
            {"title": "Koko Eating Bananas (Binary Search on Answer)", "code": "import math\npiles, h = [3, 6, 7, 11], 8\nlo, hi = 1, max(piles)\nwhile lo < hi:\n    mid = (lo + hi) // 2\n    if sum(math.ceil(p / mid) for p in piles) <= h: hi = mid\n    else: lo = mid + 1\nprint(lo)", "output": "4", "explanation": "Finds minimum feasible speed `K` in O(N log max(piles))."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "Infinite Loop in Binary Search", "trigger": "Setting `lo = mid` when `mid = (lo + hi) // 2` and `hi = lo + 1`", "message": "Time Limit Exceeded", "fix": "Always move `lo = mid + 1` or `hi = mid - 1`, or use `lo < hi` with `hi = mid` and `lo = mid + 1`."},
        ],
        "interview_questions": [
            {"question": "Why is Merge Sort preferred over QuickSort for linked lists or external sorting?", "answer": "Merge Sort accesses data sequentially, is guaranteed O(N log N) worst-case, and is stable without needing random-access indexing."},
        ],
    },
    ("dsa-problem-solving", 1): {
        "how_it_works": "By matching problem constraints and invariants to classic structures—deque for O(1) BFS queues, monotonic stacks for nearest greater/smaller elements, heaps for O(log N) priority updates, and DP tables for overlapping subproblems—we avoid redundant recomputation.",
        "subtopics": [
            {"title": "Two Pointers & Sliding Window", "summary": "Maintain a contiguous window `[left, right]` or opposing pointers to eliminate inner loops.", "code": "while window_invalid: remove(nums[left]); left += 1"},
            {"title": "Monotonic Stack & Deque", "summary": "Keep stack elements strictly increasing/decreasing to answer next-greater queries in O(N).", "code": "while st and nums[st[-1]] < x: ans[st.pop()] = x"},
            {"title": "Trees, Graphs & Dynamic Programming", "summary": "Use BFS (`deque`) for shortest unweighted paths, Dijkstra (`heapq`) for weighted paths, and DP for optimal substructure.", "code": "dist = [float('inf')] * V"},
        ],
        "types_classifications": [
            {"type": "Linear Patterns", "description": "Two Pointers, Sliding Window, Prefix Sums.", "example": "O(N) subarray problems"},
            {"type": "LIFO / FIFO / Heap", "description": "Monotonic Stack, `deque`, `heapq`.", "example": "Next Greater, Sliding Max, Dijkstra"},
            {"type": "Graph & Tree", "description": "DFS, BFS, Union-Find, Topological Sort.", "example": "Islands, Course Schedule"},
            {"type": "DP", "description": "1D/2D Memoization and Bottom-Up Tabulation.", "example": "Knapsack, LCS, LIS"},
        ],
        "line_by_line": [
            {"line": "left = 0", "explanation": "Left boundary of the sliding window."},
            {"line": "for right in range(len(nums)):", "explanation": "Expands window right by one element each step."},
            {"line": "while window_invalid():", "explanation": "Shrinks window from the left only as needed to restore validity."},
            {"line": "left += 1", "explanation": "Both pointers move forward at most N times total -> O(N)."},
        ],
        "intermediate_examples": [
            {"title": "Daily Temperatures with Monotonic Stack", "code": "temps = [73, 74, 75, 71, 69, 72, 76, 73]\nans, st = [0] * len(temps), []\nfor i, t in enumerate(temps):\n    while st and temps[st[-1]] < t:\n        idx = st.pop()\n        ans[idx] = i - idx\n    st.append(i)\nprint(ans)", "output": "[1, 1, 4, 2, 1, 1, 0, 0]", "explanation": "Each index is pushed and popped at most once -> O(N)."},
        ],
        "advanced_examples": [
            {"title": "0-1 Knapsack Space-Optimized DP", "code": "W, wt, val = 50, [10, 20, 30], [60, 100, 120]\ndp = [0] * (W + 1)\nfor w_i, v_i in zip(wt, val):\n    for cap in range(W, w_i - 1, -1):\n        dp[cap] = max(dp[cap], dp[cap - w_i] + v_i)\nprint(dp[W])", "output": "220", "explanation": "Iterating capacity backward prevents reusing the same item twice."},
        ],
        "syntax_runtime_errors": [
            {"error_type": "RecursionError / TLE on Graphs", "trigger": "Forgetting `visited` set before pushing neighbors in BFS/DFS", "message": "Cycles cause infinite revisits", "fix": "Mark nodes visited as soon as they are enqueued into the `deque`."},
        ],
        "interview_questions": [
            {"question": "When do you choose BFS over DFS?", "answer": "Use BFS when finding the shortest path (fewest edges) in an unweighted graph or traversing level-by-level; use DFS for cycle detection, topological sort, and exhaustive backtracking."},
        ],
    },
}
