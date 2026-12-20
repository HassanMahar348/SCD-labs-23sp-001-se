import multiprocessing
import string

def print_numbers():
    for i in range(1, 11):
        print(f"Number: {i}")

def print_letters():
    for letter in string.ascii_uppercase:
        print(f"Letter: {letter}")

if __name__ == "__main__":
    p1 = multiprocessing.Process(target=print_numbers)
    p2 = multiprocessing.Process(target=print_letters)

    p1.start()
    p2.start()

    p1.join()
    p2.join()
