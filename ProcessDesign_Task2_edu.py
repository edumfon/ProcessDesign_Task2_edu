


#sect.1 

import itertools 


#input for rcieving the truth table
def get_truth_table():
    n=int(input("Enter number of variables n>=2: "))
    if n<2:
        print("Number of variables must be at least 2.")
        return
    
    expected_rows = 2**n
    print(f"Enter the truth table rows (total {expected_rows} rows):")
    truth_table = []
    ch_inputs =set()



    for i in range(expected_rows):
        row = input(f"Row {i+1}: ").strip().split()

        if len(row) != n + 1:
            raise ValueError(f"Row {i+1} needs {n} inputs + 1 output.")

        try:
            row = list(map(int, row))
        except:
            raise ValueError("All values should be integers 0 or 1.")

        inputs = tuple(row[:-1])
        output = row[-1]
#validation
        if any(bit not in (0, 1) for bit in inputs):
            raise ValueError("Inputs should be 0 or 1.")
        if output not in (0, 1):
            raise ValueError("Output should be 0 or 1.")

#check for duplicate     
    if inputs in ch_inputs:
            raise ValueError(f"Duplicate input combination found: {inputs}")
            ch_inputs.add(inputs)

            truth_table.append({"inputs": inputs, "output": output})

    print("\nTruth table successfully recorded and validated.\n")
    return n, truth_table

#sect.2


def generate_canonical(n, truth_table, form):
    """
    form = 'SOP' or 'POS'
    Returns:
        canonical_expression (string)
        term_list (list of integers: minterms or maxterms)
    """

    # Variable names: A, B, C, D, ...
    variables = [chr(ord('A') + i) for i in range(n)]

    terms = []
    term_indices = []

    for index, row in enumerate(truth_table):
        inputs = row["inputs"]
        output = row["output"]

        if form == "SOP" and output == 1:
            # building minterm
            term = ""
            for var, bit in zip(variables, inputs):
                term += var if bit == 1 else var + "'"
            terms.append(term)
            term_indices.append(index)

        elif form == "POS" and output == 0:
            # building maxterm
            term = "("
            for i, (var, bit) in enumerate(zip(variables, inputs)):
                if bit == 1:
                    term += var + "'"   # complement for POS
                else:
                    term += var
                if i < n - 1:
                    term += " + "
            term += ")"
            terms.append(term)
            term_indices.append(index)

# canonical expression
    if form == "SOP":
        canonical = " + ".join(terms)
    else:
        canonical = " ".join(terms)  # POS uses multiplication between parentheses

    return canonical, term_indices

def gray_code(n):
    """Generate n-bit Gray code sequence."""
    if n == 1:
        return ["0", "1"]
    prev = gray_code(n - 1)
    return ["0" + code for code in prev] + ["1" + code for code in reversed(prev)]

#sect.3

def build_kmap(n, truth_table, form):
    """
    Builds a K-map for 2–4 variables.
    form = 'SOP' (group 1s) or 'POS' (group 0s)
    Returns a 2D grid.
    """

    if n == 2:
        rows = gray_code(1)
        cols = gray_code(1)
    elif n == 3:
        rows = gray_code(1)
        cols = gray_code(2)
    elif n == 4:
        rows = gray_code(2)
        cols = gray_code(2)
    else:
        raise ValueError("K-Map only supported for 2–4 variables.")

 # creating empty grid
    grid = [[None for _ in cols] for _ in rows]

# filling grid with truth table
    for row in truth_table:
        bits = "".join(str(b) for b in row["inputs"])
        output = row["output"]

 #  row/column index based on Gray code
        if n == 2:
            r = rows.index(bits[0])
            c = cols.index(bits[1])
        elif n == 3:
            r = rows.index(bits[0])
            c = cols.index(bits[1:])
        else:  # n == 4
            r = rows.index(bits[:2])
            c = cols.index(bits[2:])

        grid[r][c] = output

    return rows, cols, grid
def simplify_kmap(n, rows, cols, grid, form):
    """
    Simplifies a K-map by grouping 1s (SOP) or 0s (POS).
    Returns:
        simplified_expression (string)
        groups (list of lists of (r,c) coordinates)
    """

    target = 1 if form == "SOP" else 0
    visited = set()
    groups = []

    R, C = len(rows), len(cols)

    # wrap around
    def cell(r, c):
        return grid[r % R][c % C]

 # group sizes (largest first)
    sizes = [16, 8, 4, 2, 1]

    for size in sizes:
        for r in range(R):
            for c in range(C):

                # if this cell isn't target
                if cell(r, c) != target:
                    continue

                #  horizontal groups
                if size in [2, 4, 8, 16]:
                    group = [(r, (c + i) % C) for i in range(size) if size <= C]
                    if all(cell(rr, cc) == target for rr, cc in group):
                        if not any((rr, cc) in visited for rr, cc in group):
                            groups.append(group)
                            visited.update(group)

                # Try vertical groups
                if size in [2, 4, 8, 16]:
                    group = [((r + i) % R, c) for i in range(size) if size <= R]
                    if all(cell(rr, cc) == target for rr, cc in group):
                        if not any((rr, cc) in visited for rr, cc in group):
                            groups.append(group)
                            visited.update(group)

                # single cell
                if size == 1:
                    if (r, c) not in visited:
                        groups.append([(r, c)])
                        visited.add((r, c))

# converting groups into simplified Boolean terms
    simplified_terms = []

    variables = [chr(ord('A') + i) for i in range(n)]

    for group in groups:
        # determines which bits stay constant across the group
        bits = []

        for var_index in range(n):
            values = []
            for (r, c) in group:
                # Extract input bits from row/col labels
                if n == 2:
                    bitstring = rows[r] + cols[c]
                elif n == 3:
                    bitstring = rows[r] + cols[c]
                else:  # n == 4
                    bitstring = rows[r] + cols[c]

                values.append(bitstring[var_index])

            # If all bits same → keep it
            if all(v == values[0] for v in values):
                bits.append(values[0])
            else:
                bits.append(None)

        # Build term
        term = ""
        if form == "SOP":
            for var, b in zip(variables, bits):
                if b == "1":
                    term += var
                elif b == "0":
                    term += var + "'"
        else:  # POS
            inside = []
            for var, b in zip(variables, bits):
                if b == "1":
                    inside.append(var + "'")
                elif b == "0":
                    inside.append(var)
            term = "(" + " + ".join(inside) + ")"

        simplified_terms.append(term)

# final expression
    if form == "SOP":
        simplified = " + ".join(t for t in simplified_terms if t)
    else:
        simplified = " ".join(t for t in simplified_terms if t)

    return simplified, groups

#sect.4
def evaluate_expression(expr, inputs, variables):
    """
    Evaluates a simplified Boolean expression for a given input tuple.
    expr: simplified expression string (e.g., A'B + C)
    inputs: tuple like (1,0,1)
    variables: ['A','B','C']
    """

# local dictionary mapping A=1, B=0, etc.
    env = {}
    for var, bit in zip(variables, inputs):
        env[var] = bit
        env[var + "'"] = 1 - bit  # complement

# replace Boolean operators with Python equivalents
    python_expr = expr.replace("+", " or ").replace("", "")
    python_expr = python_expr.replace(" ", "")
    python_expr = python_expr.replace("'", "_not")

# build complemented variables
    for var in variables:
        python_expr = python_expr.replace(var + "_not", str(1 - env[var]))
        python_expr = python_expr.replace(var, str(env[var]))

    return int(eval(python_expr))


def validate(n, truth_table, simplified_expr):
    variables = [chr(ord('A') + i) for i in range(n)]

    for row in truth_table:
        inputs = row["inputs"]
        expected = row["output"]
        actual = evaluate_expression(simplified_expr, inputs, variables)

        if expected != actual:
            return "FAIL"
    return "PASS"
#sect.5
def print_results(n, truth_table, canonical, indices, rows, cols, grid, groups, simplified, result):
    print("\n=== FINAL OUTPUT ===\n")

    print("1. Truth Table:")
    for row in truth_table:
        print(row["inputs"], "->", row["output"])

    print("\n2. Canonical Equation:")
    print(canonical)

    print("\n3. Minterm/Maxterm List:")
    print(indices)

    print("\n4. K-Map Grouping:")
    print("Rows:", rows)
    print("Cols:", cols)
    for g in groups:
        print("Group:", g)

    print("\n5. Simplified Boolean Expression:")
    print(simplified)

    print("\n6. Validation Result:")
    print(result)

if __name__ == "__main__":
    n, truth_table = get_truth_table()
    print(n, truth_table)
