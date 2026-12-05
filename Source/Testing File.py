import time
import Process
import Philosopher
from threading import Thread, Lock

SHARED_VALUES = 5
mutexes = [SHARED_VALUES]
ITERATIONS = 5

if __name__ == '__main__':
    cTracker = [ITERATIONS, SHARED_VALUES]
    avg = 0
    run_Philosopher = [SHARED_VALUES]
    processes = [SHARED_VALUES]
    processes[0] = Process.Process(0, 0, 0, 0)
    processes[1] = Process.Process(1, 0, 0, 0)
    processes[2] = Process.Process(2, 0, 0, 0)
    processes[3] = Process.Process(3, 0, 0, 0)
    processes[4] = Process.Process(4, 0, 0, 0)
    for i in range(SHARED_VALUES):
        mutexes[i] = Lock()
        run_Philosopher[i] = Philosopher.Philosopher(i, ITERATIONS, mutexes[i], SHARED_VALUES, processes[i])

    tStart = time.time() #Divide by seconds

    for i in range(SHARED_VALUES):
        run_Philosopher[i].start()

    tTotal = time.time() - tStart
    for i in range(SHARED_VALUES):
        timeStamps = run_Philosopher[i].timeStamps()
        waitTimes = run_Philosopher[i].waitTimes()
        elapsed = run_Philosopher[i].elapsed()
        print("\nPhilosopher ", i + 1, " time table:\n            | Round 1       | Round 2       | Round 3       | Round 4       | Round 5       | Round 6       | Round 7       | Round 8       | Round 9       | Round 10 \n time eating ")

        for j in range(ITERATIONS):
            print(f"{'|':>8s}{timeStamps[j]:<2d}-{elapsed[j]:<2d}")
            cTracker[j][i] = timeStamps[j]

        print("\nwait times  ")
        for j in range(ITERATIONS):
            print(f"{'|':>14s}{waitTimes[j]:<2d}-{waitTimes[j]:d}")
            avg += waitTimes[j]

        temp = 0
        counter = 0
        round = 0
        concurrent = 0
        for i in range(ITERATIONS):
            for j in range(SHARED_VALUES-1):
                temp = cTracker[i][j]
                counter = 1
                for k in range(j+1, SHARED_VALUES):
                    if(cTracker[i][k] == temp):
                        counter += 1
                if counter > concurrent:
                    concurrent = counter
                    round = i

        avg /= ITERATIONS * SHARED_VALUES

        print(f"\n\nTotal elapsed time: {tTotal}\n")
        print(f"\nHighest concurrent processors running: {concurrent}\n at round: {round}\n" )
        print(f"\nAverage time for all processes: {avg}s\n")