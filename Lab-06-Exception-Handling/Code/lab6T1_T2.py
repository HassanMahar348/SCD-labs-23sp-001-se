import math

from numpy import mod

def get_safe_integer(prompt):
    attempts = 3
    for i in range(attempts):
        try:
            user_input = input(prompt).strip()
            if not user_input: raise ValueError("Input khali hai.")
            value = int(user_input)
            if value < 0: raise ValueError("Negative numbers allow nahi hain.")
            return value
        except ValueError as e:
            print(f"Error: {e} (Baqi attempts: {attempts - (i + 1)})")
            if i == attempts - 1:
                raise Exception("Too many invalid attempts. Operation canceled.")

def add_opration(a, b): return a + b
def subtract_opration(a, b): return a - b
def multiply_opration(a, b): return a * b
def divide_opration(a, b): return a / b
def floor_divide_opration(a, b): return a // b
def modulus_opration(a, b): return a % b
def power_opration(a, b): return math.pow(a, b)
def sqrt_opration(a): return math.sqrt(a)
def log_opration(a): return math.log10(a)
def factorial_opration(a): 
    if a > 100: raise OverflowError("Result too large (Overflow)")
    return math.factorial_opration(a)


def execute_safe_operation(func, *args):
    try:
        return func(*args)
    except ZeroDivisionError: return "Error: Cannot divide by zero"
    except ValueError: return "Error: Invalid value for this math operation"
    except OverflowError: return "Error: Result too large (Overflow)"
    except Exception as e: return f"Unexpected Error: {e}"

if __name__ == "__main__":
    try:
        print("\n[Testing Addition]")
        n_1 = get_safe_integer("Pehla number dein: ")
        n_2 = get_safe_integer("Dosra number dein: ")
        print(f"Result: {execute_safe_operation(add_opration, n_1, n_2)}")
        
        print("\n[Testing Subtraction]")
        n_3 = get_safe_integer("Pehla number dein: ")
        n_4 = get_safe_integer("Dosra number dein: ")
        print(f"Result: {execute_safe_operation(subtract_opration, n_3, n_4)}")
        
        print("\n[Testing Multiplication]")
        n_5 = get_safe_integer("Pehla number dein: ")
        n_6 = get_safe_integer("Dosra number dein: ")
        print(f"Result: {execute_safe_operation(multiply_opration, n_5, n_6)}")
        
        print("\n[Testing Division]")
        div_1 = get_safe_integer("Divide karne ke liye pehla number dein: ")
        div_2 = get_safe_integer("Divide karne ke liye dosra number dein: ")
        print(f"Result: {execute_safe_operation(divide_opration, div_1, div_2)}")
        
        print("\n[Testing Floor Division]")
        div_3 = get_safe_integer("Divide karne ke liye pehla number dein: ")
        div_4 = get_safe_integer("Divide karne ke liye dosra number dein: ")
        print(f"Result: {execute_safe_operation(floor_divide_opration, div_3, div_4)}")
        
        print("\n[Testing Modulus]")
        mod_1 = get_safe_integer("Modulus ke liye pehla number dein: ")  
        mod_2 = get_safe_integer("Modulus ke liye dosra number dein: ")
        print(f"Result: {execute_safe_operation(modulus_opration, mod_1, mod_2)}")
        
        print("\n[Testing Power]")
        base_n = get_safe_integer("Base number dein: ")
        exponent_n = get_safe_integer("Exponent number dein: ")   
        print(f"Result: {execute_safe_operation(power_opration, base_n, exponent_n)}")
        
        print("\n[Testing Square Root]")
        n_7 = get_safe_integer("Number dein: ")
        print(f"Result: {execute_safe_operation(sqrt_opration, n_7)}")
        
        print("\n[Testing Logarithm]")
        n_8 = get_safe_integer("Logarithm nikalne ke liye number dein (>0): ")
        print(f"Result: {execute_safe_operation(log_opration, n_8)}")
        print("\n[Testing Factorial]")
        fact_num = get_safe_integer("Factorial nikalne ke liye number dein: ")
        print(f"Result: {execute_safe_operation(factorial_opration, fact_num)}")
    except Exception as e:
        print(f"\n[System Alert]: {e}")