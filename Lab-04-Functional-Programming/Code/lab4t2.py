from functools import reduce
marks = [45, 78, 32, 90, 55, 67, 48, 88, 41, 73]
print("Original marks: ", marks)
 
curved = list(map(lambda m: min(m * 1.05, 100), marks))
curved = list(map(lambda m: round(m, 2), curved))
print("Curved marks (+5%): ", curved)
passing = list(filter(lambda m: m >= 50, curved))
print("Passing marks (>= 50): ", passing)
 
if len(passing) > 0:
    total = reduce(lambda a, b: a + b, passing)
    average = total / len(passing)
    print("Total of passing marks: ", round(total, 2))
    print("Average mark: ", round(average, 2))
else:
    print("No student passed, so no average")