import time
import Process
import Philosopher
from threading import Thread, Lock

SHARED_VALUES = 5
mutexes = [SHARED_VALUES]
ITERATIONS = 5

if __name__ == '__main__':
    cTracker = []
    avg = 0
    mutexes = [Lock()] * SHARED_VALUES
    processes = [Process.Process(i, 5, 0, 0) for i in range(SHARED_VALUES)]
    print(f"test 1\n")
    run_Philosopher = [Philosopher.Philosopher(i, ITERATIONS, mutexes, SHARED_VALUES, processes[i]) for i in range(SHARED_VALUES)]
    print(f"test 2\n")

    tStart = time.time() #Divide by seconds

    for i in range(SHARED_VALUES):
        print(f"[Thread] {i}")
        run_Philosopher[i].start()

    tTotal = time.time() - tStart