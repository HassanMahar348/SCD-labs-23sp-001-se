import threading

def write_file():
    name = threading.current_thread().name
    messages = ["Assalamo Alaikum", "My name is Hassan", "this is task 2"]
    
    with open("data_001.txt", "w") as f:
        for line_num, msg in enumerate(messages, start=1):
            f.write(msg + "\n")
            print(f"[{name}] Line {line_num}: Writing to data_001.txt")

def read_file():
    name = threading.current_thread().name
    with open("data_001.txt", "r") as f:
        for line_num, line in enumerate(f, start=1):
            print(f"[{name}] Line {line_num}: {line.strip()}")

def log_messages(total_lines):
    name = threading.current_thread().name
    for line_num in range(1, total_lines + 1):
        print(f"[{name}] Line {line_num}: System status OK")

t_writer = threading.Thread(target=write_file, name="Writer")
t_writer.start()
t_writer.join()

with open("data_001.txt", "r") as f:
    line_count = len(f.readlines())

t_reader = threading.Thread(target=read_file, name="Reader")
t_logger = threading.Thread(target=log_messages, args=(line_count,), name="Logger")

t_reader.start()
t_logger.start()

t_reader.join()
t_logger.join()
