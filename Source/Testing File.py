import time
import Process
import Philosopher
from threading import Thread, Lock, Semaphore

SHARED_VALUES = 5 #How many different processes there should be
mutexes = [SHARED_VALUES]
ITERATIONS = 5 #How many times processes should run
SHARED_LOCKS = 2 #shared locks for semaphores

if __name__ == '__main__':
    cTracker = []
    avg = 0
    mutexes = [Lock()] * SHARED_VALUES #Mutexes
    semaphores = [Semaphore(SHARED_LOCKS)] * SHARED_VALUES #Semaphores
    processes = [Process.Process(i, 5, 0, 0) for i in range(SHARED_VALUES)]
    print(f"test 1\n")
    run_Philosopher = [Philosopher.Philosopher(i, ITERATIONS, mutexes, SHARED_VALUES, processes[i]) for i in range(SHARED_VALUES)] #Dining Philosophers for Mutexes
    run_Philosopher_Semaphores = [Philosopher.Philosopher(i, ITERATIONS, mutexes, SHARED_VALUES, processes[i]) for i in range(SHARED_VALUES)] #Dining Philosophers for Semaphores
    print(f"test 2\n")

    tStart = time.time() #Divide by seconds
    """
    for i in range(SHARED_VALUES):
        print(f"[Thread] {i} (Mutexes)")
        run_Philosopher[i].start()
    print(f"Finished running processes through mutexes")
    """
    for i in range(SHARED_VALUES):
        print(f"[Thread] {i} (Semaphores)")
        run_Philosopher_Semaphores[i].start()

    tTotal = time.time() - tStart