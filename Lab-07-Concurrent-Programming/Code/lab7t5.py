import threading
import multiprocessing
import time

def count_loop():
    for _ in range(1, 5_000_001):
        pass

if __name__ == "__main__":
    start_time = time.time()
    thread_1 = threading.Thread(target=count_loop)
    thread_2 = threading.Thread(target=count_loop)
    thread_1.start()
    thread_2.start()
    thread_1.join()
    thread_2.join()
    thread_time = time.time() - start_time
    print(f"2 Threads Time: {thread_time:.4f} seconds")

    start_time = time.time()
    p1 = multiprocessing.Process(target=count_loop)
    p2 = multiprocessing.Process(target=count_loop)
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    process_time = time.time() - start_time
    print(f"2 Processes Time: {process_time:.4f} seconds")
