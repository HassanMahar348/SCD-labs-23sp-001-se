def process_list(func, data):
    result = []
    for item in data:
        result.append(func(item))
    return result

def filter_list(func, data):
    result = []
    for item in data:
        if func(item):
            result.append(item)
    return result

def add_ten(x):
    return x + 10
def half(x):
    return x / 2 
def negate(x):
    return -x
def odd_list(x):
    return x % 2 != 0
def even_list(x):
    return x % 2 == 0
 
numbers = [1,2,3,4,5]
print("Original list:", numbers)
print("Add 10      :", process_list(add_ten, numbers))
print("Half        :", process_list(half, numbers))
print("Negate      :", process_list(negate, numbers))
print("Odd numbers :", filter_list(odd_list, numbers))
print("Even numbers:", filter_list(even_list, numbers))