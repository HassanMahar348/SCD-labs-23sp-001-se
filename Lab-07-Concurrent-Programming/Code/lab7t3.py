import threading
import time

def thread_a():
    for i in range(5):
        print(f"Thread A - {i+1}")
        time.sleep(0.1)

def thread_b():
    for i in range(5):
        print(f"Thread B - {i+1}")
        time.sleep(0.3)

thread_1 = threading.Thread(target=thread_a)
thread_2 = threading.Thread(target=thread_b)

thread_1.start()
thread_2 .start()

thread_1.join()
thread_2.join()
