from Process import *
import time

class PriorityProc(Process):
    #Constructor-------------------------------------------------------------------
    def __init__(self, ID, BurstTime, Priority, Arrival):
        super().__init__(ID, BurstTime, Priority, Arrival)

        self.remainingBurstTime = self.BurstTime
        self.finished = False

    # Override the run method for priority scheduling
    def run(self):
        print(f"[Thread] p{self.ID} initialized (Priority: {self.Priority}, Arrival: {self.Arrival}s)")

        while self.remainingBurstTime > 0 and not self.finished:
            self.run_event.wait()
            self.run_event.clear()

            if self.finished:
                break

            exeTime = self.remainingBurstTime
            print(f"p{self.ID} running for {exeTime} time units (Priority: {self.Priority})")

            time.sleep(exeTime)

            self.pause_event.set()

#-------------------------------------------------------------------
def runThread(process_set):
    # Sort processes by arrival time first
    remaining_procs = sorted(
        [
            PriorityProc(p.ID, p.BurstTime, p.Priority, p.Arrival)
            for p in process_set
        ],
        key=lambda x: (x.Arrival, x.ID)
    )

    for proc in remaining_procs:
        proc.start()

    ready_list = []
    currentTime = 0

    while remaining_procs or ready_list:
        # Move any processes that have arrived by currentTime into the ready list
        arrived = [p for p in remaining_procs if p.Arrival <= currentTime]
        for p in arrived:
            remaining_procs.remove(p)
            ready_list.append(p)

        # If nothing has arrived yet, advance time to the next arrival
        if not ready_list:
            next_arrival = remaining_procs[0].Arrival
            print(f"\nTime {currentTime}s -> {next_arrival}s: CPU idle")
            currentTime = next_arrival
            continue

        # Pick highest-priority ready process (lower Priority value = higher priority)
        # Tie-breakers: earlier arrival, then lower ID
        ready_list.sort(key=lambda x: (x.Priority, x.Arrival, x.ID))
        process = ready_list.pop(0)

        print(f"\nTime {currentTime}s: Scheduler gives CPU to p{process.ID} (Priority: {process.Priority})")

        process.pause_event.clear()
        process.run_event.set()

        process.pause_event.wait()

        exeTime = process.remainingBurstTime
        currentTime += exeTime
        process.remainingBurstTime = 0

        print(f"p{process.ID} finished at {currentTime}s")
        process.finished = True
        process.run_event.set()
        process.join()


if __name__ == "__main__":
    p1 = Process(1, 9, 2, 3)
    p2 = Process(2, 5, 1, 1)
    p3 = Process(3, 3, 3, 0)
    p4 = Process(4, 13, 1, 2)
    processSet = [p1, p2, p3, p4]
    runThread(processSet)