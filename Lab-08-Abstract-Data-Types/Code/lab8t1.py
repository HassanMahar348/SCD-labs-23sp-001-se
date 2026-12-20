class Matrix:
    def __init__(self, rows, columns, fill_value=0):
        self.rows = rows
        self.columns = columns
        self.data = [[fill_value for _ in range(columns)] for _ in range(rows)]

    def get(self, row, column):
        return self.data[row][column]

    def set(self, row, column, value):
        self.data[row][column] = value

    def add(self, other):
        if self.rows != other.rows or self.columns != other.columns:
            raise ValueError("Matrices must have the same dimensions for addition.")
        result = Matrix(self.rows, self.columns)
        for r in range(self.rows):
            for c in range(self.columns):
                result.set(r, c, self.get(r, c) + other.get(r, c))
        return result

    def multiply(self, other):
        if self.columns != other.rows:
            raise ValueError("Columns of first matrix must equal rows of second matrix.")
        result = Matrix(self.rows, other.columns)
        for r in range(self.rows):
            for c in range(other.columns):
                total = sum(self.get(r, k) * other.get(k, c) for k in range(self.columns))
                result.set(r, c, total)
        return result

    def transpose(self):
        result = Matrix(self.columns, self.rows)
        for r in range(self.rows):
            for c in range(self.columns):
                result.set(c, r, self.get(r, c))
        return result

    def display(self):
        for row in self.data:
            print(" ".join(f"{val:4}" for val in row))
        print()


# Example Usage
m1 = Matrix(2, 2)
m1.set(0, 0, 1); m1.set(0, 1, 2)
m1.set(1, 0, 3); m1.set(1, 1, 4)

m2 = Matrix(2, 2, 5)
print("Matrix 1:")
m1.display()
print("Matrix 2:")
m2.display()
print("Addition (M1 + M2):")
m1.add(m2).display()

print("Transpose of M1:")
m1.transpose().display()
