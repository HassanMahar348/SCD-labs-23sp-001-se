class SparseMatrix:
    def __init__(self, rows, columns):
        self.rows = rows
        self.columns = columns
        self.coo = {}

    def set(self, row, column, value):
        if value == 0:
            self.coo.pop((row, column), None)
        else:
            self.coo[(row, column)] = value

    def get(self, row, column):
        return self.coo.get((row, column), 0)

    def non_zero_count(self):
        return len(self.coo)

    def to_csr(self):
        values = []
        col_indices = []
        row_ptr = [0] * (self.rows + 1)

        sorted_items = sorted(self.coo.items())
        for (r, c), val in sorted_items:
            values.append(val)
            col_indices.append(c)
            row_ptr[r + 1] += 1

        for i in range(1, self.rows + 1):
            row_ptr[i] += row_ptr[i - 1]

        return values, col_indices, row_ptr

    def transpose(self):
        result = SparseMatrix(self.columns, self.rows)
        for (r, c), val in self.coo.items():
            result.set(c, r, val)
        return result

    def add(self, other):
        if self.rows != other.rows or self.columns != other.columns:
            raise ValueError("Dimensions must match for addition.")
        result = SparseMatrix(self.rows, self.columns)
        all_keys = set(self.coo.keys()).union(other.coo.keys())
        for r, c in all_keys:
            total = self.get(r, c) + other.get(r, c)
            result.set(r, c, total)
        return result

    def to_dense(self):
        dense = [[0 for _ in range(self.columns)] for _ in range(self.rows)]
        for (r, c), val in self.coo.items():
            dense[r][c] = val
        return dense

sm1 = SparseMatrix(3, 3)
sm1.set(0, 1, 5)
sm1.set(2, 0, 8)

print("Non-zero count:", sm1.non_zero_count())
print("CSR Format (values, col_indices, row_ptr):", sm1.to_csr())
print("Dense Matrix:", sm1.to_dense())
