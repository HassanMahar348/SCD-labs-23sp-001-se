import threading

def print_a():
    for _ in range(5):
        print("Hello from A")
        
def print_b():
    for _ in range(5):
        print("Hello from B")
        
thread_1 = threading.Thread(target=print_a)
thread_2 = threading.Thread(target=print_b)

thread_1.start()
thread_2.start()

thread_1.join()
thread_2.join()
