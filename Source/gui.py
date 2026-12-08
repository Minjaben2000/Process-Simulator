#gui for the process simulator
#run: python3 Source/gui.py

import tkinter as tk
from tkinter import ttk
import random
import queue
import threading
import time
from collections import deque

#memory allocation isn't here yet, waiting on the memory allocation code, that branch doesn't have any code yet


#==================================================================================
#cpu scheduling tab
#still waiting on: sjf, mlfq
#==================================================================================

#[id, arrival, burst, priority]
processes = []
next_id = 1
colors = ["red", "orange", "yellow", "lightgreen", "lightblue", "violet"]


def add_process():
    global next_id
    try:
        p = [next_id, int(arrival_box.get()), int(burst_box.get()), int(priority_box.get())]
    except ValueError:

        #not a number
        return
    next_id += 1
    processes.append(p)
    process_list.insert(tk.END, f"P{p[0]}  arrival={p[1]}  burst={p[2]}  priority={p[3]}")


def add_random():
    for box, low, high in [(arrival_box, 0, 10), (burst_box, 1, 10), (priority_box, 0, 5)]:
        box.delete(0, tk.END)
        box.insert(0, random.randint(low, high))
    add_process()


def remove_process():
    if process_list.curselection():
        i = process_list.curselection()[0]
        processes.pop(i)
        process_list.delete(i)


#fcfs, copied from FCFS.py
#changed it to use my lists instead of Process objects
#took out start() and join() because the threads sleep for the burst time and it froze the window
#it keeps track of the time now and saves (id, start, end) so i can draw the chart
#if nothing has arrived yet it just waits until the next process shows up
def fcfs(process_set):
    process_queue = queue.PriorityQueue()
    for process in process_set:

        #sorts by arrival like FirstComeProcess does, the id is there in case two arrive at the same time
        process_queue.put((process[1], process[0], process))

    run_list = []
    current_time = 0
    while not process_queue.empty():
        process = process_queue.get()[2]

        #added these 3 lines to keep track of the time and save when each process starts and ends
        current_time = max(current_time, process[1])
        run_list.append((process[0], current_time, current_time + process[2]))
        current_time += process[2]

    return run_list


#round robin, copied from runThread() in RoundRobin.py
#changed it to use my lists instead of RRobin objects so remainingBurstTime is a dict now
#took out the threads and time.sleep so the window doesn't freeze
#it saves (id, start, end) every time a process gets the cpu so i can draw the chart
#the original put every process in the queue at time 0, i changed it so they only go in once they arrive
def round_robin(process_set, quantum):
    ready_queue = deque()
    sorted_process_set = sorted(process_set, key=lambda x: x[1])

    remainingBurstTime = {}
    for process in sorted_process_set:
        remainingBurstTime[process[0]] = process[2]

    currentTime = 0
    run_list = []

    #next process that hasn't arrived yet
    i = 0

    while ready_queue or i < len(sorted_process_set):

        #added this to put processes in the queue once they arrive
        while i < len(sorted_process_set) and sorted_process_set[i][1] <= currentTime:
            ready_queue.append(sorted_process_set[i][0])
            i += 1

        #added this too, if nothing is ready it skips ahead to the next arrival
        if not ready_queue:
            currentTime = sorted_process_set[i][1]
            continue

        process = ready_queue.popleft()
        exeTime = min(quantum, remainingBurstTime[process])

        #added this line to save when the process starts and ends
        run_list.append((process, currentTime, currentTime + exeTime))
        currentTime += exeTime
        remainingBurstTime[process] -= exeTime

        #added this, anything that arrived while this one was running goes in line before it
        while i < len(sorted_process_set) and sorted_process_set[i][1] <= currentTime:
            ready_queue.append(sorted_process_set[i][0])
            i += 1

        if remainingBurstTime[process] > 0:
            ready_queue.append(process)

    return run_list


#priority, copied from runThread() in PS.py (Priority-Scheduling branch)
#changed it to use my lists instead of PriorityProc objects so remainingBurstTime is a dict now
#took out the threads, time.sleep and the prints so the window doesn't freeze
#it saves (id, start, end) every time a process gets the cpu so i can draw the chart
def priority(process_set, preemptive):
    remaining_procs = sorted(process_set, key=lambda x: (x[1], x[0]))

    remainingBurstTime = {}
    for process in remaining_procs:
        remainingBurstTime[process[0]] = process[2]

    ready_list = []
    currentTime = 0
    run_list = []

    while remaining_procs or ready_list:
        arrived = [p for p in remaining_procs if p[1] <= currentTime]
        for p in arrived:
            remaining_procs.remove(p)
            ready_list.append(p)

        if not ready_list:
            currentTime = remaining_procs[0][1]
            continue

        #lower priority number = higher priority, ties go to earlier arrival then lower id
        ready_list.sort(key=lambda x: (x[3], x[1], x[0]))
        process = ready_list.pop(0)

        exeTime = 1 if preemptive else remainingBurstTime[process[0]]

        #added this, preemptive runs 1 at a time so if the same process ran last
        #it just makes the last bar longer instead of drawing a bunch of tiny bars
        if run_list and run_list[-1][0] == process[0] and run_list[-1][2] == currentTime:
            run_list[-1] = (process[0], run_list[-1][1], currentTime + exeTime)
        else:
            run_list.append((process[0], currentTime, currentTime + exeTime))

        currentTime += exeTime
        remainingBurstTime[process[0]] -= exeTime

        if remainingBurstTime[process[0]] > 0:
            ready_list.append(process)

    return run_list


#sjf isn't here yet, waiting on the sjf code, ShorestJobFirst.py doesn't run yet on main or MysteriousCactus-patch-1
#mlfq isn't here yet, waiting on the mlfq code, runThread() in MLFQ.py doesn't return anything yet so there's nothing to draw


def run_clicked():
    if algorithm.get() == "FCFS":
        slices = fcfs(processes)
    elif algorithm.get() == "Round Robin":
        slices = round_robin(processes, int(quantum_box.get()))
    elif algorithm.get() == "Priority (Non-preemptive)":
        slices = priority(processes, False)
    elif algorithm.get() == "Priority (Preemptive)":
        slices = priority(processes, True)
    draw_chart(slices)


def draw_chart(slices):
    chart.delete("all")
    if not slices:
        return
    scale = 760 / slices[-1][2]
    for pid, start, end in slices:
        chart.create_rectangle(20 + start * scale, 20, 20 + end * scale, 70, fill=colors[pid % len(colors)])
        chart.create_text(20 + (start + end) / 2 * scale, 45, text=f"P{pid}")
        chart.create_text(20 + start * scale, 80, text=start)
    chart.create_text(780, 80, text=slices[-1][2])


#==================================================================================
#banker's algorithm tab
#nothing to wait on, Banker's.py is done
#==================================================================================

#banker's, copied from run() in Banker's.py (Banker's-Algorithm branch)
#changed it to save the process number instead of a Process object
#took out the prints
def bankers(allocated, maxRes, available):
    finished = [False] * len(allocated)
    need = [[m - a for m, a in zip(row_m, row_a)] for row_m, row_a in zip(maxRes, allocated)]
    rlist = []

    while any(n == False for n in finished):
        hasAllocated = False
        for p in range(len(allocated)):
            if not finished[p]:
                if all(i <= j for i, j in zip(need[p], available)):
                    hasAllocated = True
                    finished[p] = True
                    rlist.append(p)
                    available = [avail + allo for avail, allo in zip(available, allocated[p])]
        if not hasAllocated:
            return rlist, False

    return rlist, True


#turns the text in a box into a list of rows, one process per line, numbers split by spaces
def read_rows(box):
    rows = []
    for line in box.get("1.0", tk.END).strip().split("\n"):
        if line.strip():
            rows.append([int(x) for x in line.split()])
    return rows


def bankers_random():
    allocated_box.delete("1.0", tk.END)
    max_box.delete("1.0", tk.END)
    available_box.delete(0, tk.END)

    #5 processes, 3 resources, allocated can't be more than max
    for p in range(5):
        maxRow = [random.randint(0, 9) for r in range(3)]
        allocatedRow = [random.randint(0, m) for m in maxRow]
        max_box.insert(tk.END, " ".join(str(x) for x in maxRow) + "\n")
        allocated_box.insert(tk.END, " ".join(str(x) for x in allocatedRow) + "\n")
    available_box.insert(0, " ".join(str(random.randint(0, 5)) for r in range(3)))


def bankers_clicked():
    try:
        allocated = read_rows(allocated_box)
        maxRes = read_rows(max_box)
        available = [int(x) for x in available_box.get().split()]
    except ValueError:

        #not a number
        return

    order, safe = bankers(allocated, maxRes, available)
    order_text = " ".join(f"P{p}" for p in order)
    if safe:
        bankers_result.config(text=f"safe, order: {order_text}")
    else:
        bankers_result.config(text=f"deadlock, {len(allocated) - len(order)} processes can't finish (finished: {order_text})")


#==================================================================================
#page replacement tab
#still waiting on: lru, opt
#==================================================================================

#Disk, PageTable, FrameTable and FIFO copied from PageReplacement.py (Page-Replacement branch)
#didn't really change anything, they don't use threads or sleep so they work as is
class Disk:
    """
    This class is used to represent a disk

    * True means that page is in the disk
    """
    __storage = None

    def __init__(self, size: int) -> None:
        self.__storage = [True] * size

    def getItem(self, idx: int) -> bool:
        return self.__storage[idx]

    def setItem(self, idx: int, val: bool) -> None:
        self.__storage[idx] = val


class PageTable:
    """
    This class is used to represent a page table

    * -1 refers to page not being in a frame
    """
    __table = None

    def __init__(self, size: int) -> None:
        self.__table = [[-1, False] for _ in range(size)]

    def getValidBit(self, idx: int) -> int | bool:
        return self.__table[idx][1]

    def setValidBit(self, idx: int, val: bool) -> None:
        self.__table[idx][1] = val

    def getFrame(self, idx: int) -> int | bool:
        return self.__table[idx][0]

    def setFrame(self, idx: int, val: int) -> None:
        self.__table[idx][0] = val


class FrameTable:
    """
    This class is used to represent a frame table

    * True means that frame is free
    * False means that frame is filled
    """
    __table = None
    def __init__(self, size: int) -> None:
        self.__table = [True] * size

    def __iter__(self):
        for frame in self.__table:
            yield frame

    def getNextAvailable(self) -> int:
        return self.__table.index(True)

    def getFrame(self, idx: int) -> bool:
        return self.__table[idx]

    def setFrame(self, idx: int, val: bool) -> None:
        self.__table[idx] = val


#took out the commented out print lines, everything else is the same
def FIFO(refString: str, numFrames: int, numPages: int):
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0
    oldQueue = queue.Queue()

    for page in refStringInt:
        if not pageTable.getValidBit(page):
            numFaults += 1
            disk.setItem(page, False)

            if any(frameTable):
                frameidx = frameTable.getNextAvailable()
                frameTable.setFrame(frameidx, False)

                pageTable.setFrame(page, frameidx)
                pageTable.setValidBit(page, True)

                oldQueue.put(page)
            else:
                victim = oldQueue.get()
                disk.setItem(victim, True)

                frame = pageTable.getFrame(victim)
                pageTable.setFrame(victim, -1)
                pageTable.setValidBit(victim, False)

                pageTable.setValidBit(page, True)
                pageTable.setFrame(page, frame)

                oldQueue.put(page)
        else:
            continue

    return numFaults


#lru isn't here yet, waiting on the page replacement code, LRU() is still empty in PageReplacement.py
#opt isn't here yet, waiting on the page replacement code, OPT() is still empty in PageReplacement.py


def page_clicked():
    refString = ref_box.get()
    try:
        maxFrames = int(frames_box.get())

        #the number of pages is just the biggest page number + 1
        numPages = max(int(x) for x in refString.split(",")) + 1
    except ValueError:

        #not a number
        return

    #same loop as run() in PageReplacement.py, 1 frame up to max frames
    faults = []
    for i in range(1, maxFrames + 1):
        if page_algorithm.get() == "FIFO":
            faults.append(FIFO(refString, i, numPages))
    draw_faults(faults)


def draw_faults(faults):
    fault_chart.delete("all")
    if not faults or max(faults) == 0:
        return
    width = 760 / len(faults)
    for i in range(len(faults)):
        x = 20 + i * width
        height = faults[i] / max(faults) * 140
        fault_chart.create_rectangle(x + 5, 170 - height, x + width - 5, 170, fill="lightblue")
        fault_chart.create_text(x + width / 2, 160 - height, text=faults[i])
        fault_chart.create_text(x + width / 2, 182, text=i + 1)
    fault_chart.create_text(400, 200, text="number of frames (the number on top is the page faults)")


#==================================================================================
#dining philosophers tab
#still waiting on: a run function from Process-Synchronization that returns the wait times
#==================================================================================

#Philosopher copied from Philosopher.py (Process-Synchronization branch)
#dining philosophers doesn't have a run function yet, so i copied the setup from Testing File.py into philosophers_clicked()
#once there's a run function that returns the wait times i'll use that instead
#took out the Process object and the run/pause events, the process thread was never started so it just waited 1 second, i use a sleep for eating instead
#took out the prints and timeStamps and elapsed because i only show the wait times
#made Delay() shorter so it doesn't take forever
class Philosopher(threading.Thread):

    def __init__(self, Number: int, Iter: int, mutex, Processes: int):
        super().__init__()
        self.__Number = Number
        self.__Iterations = Iter
        self.__mutex = mutex
        self.__Processes = Processes

        #changed this, before timeStamps, waitTime and elapsed were all the same list
        self.__waitTime = [0] * Iter

    def Name(self) -> int:
        return self.__Number

    def Delay(self):
        time.sleep(0.1)

    @property
    def waitTimes(self) -> list[int]:
        return self.__waitTime

    def run(self):
        left = self.__mutex[self.__Number]
        right = self.__mutex[(self.__Number + 1) % self.__Processes]

        for i in range(self.__Iterations):
            self.Delay()
            temp = time.time()

            #changed this, if it gets the left one but not the right one it puts the left one back down and tries again
            #before it held onto the left one, so if everyone grabbed their left one at the same time they all waited forever
            while True:
                while not left.acquire(False):
                    time.sleep(random.uniform(0.01, 0.05))

                #added the "not" here, it was missing so it kept looping when it did get the lock
                if not right.acquire(False):
                    left.release()
                    time.sleep(random.uniform(0.01, 0.05))
                else:
                    break

            self.__waitTime[i] = time.time() - temp

            #eating
            time.sleep(0.1)

            #changed this, they always hold both here so it just releases them
            #semaphores don't have locked() so the old way didn't work with semaphores
            left.release()
            right.release()


def philosophers_clicked():
    try:
        SHARED_VALUES = int(philosophers_box.get())
        ITERATIONS = int(iterations_box.get())
        SHARED_LOCKS = int(sem_count_box.get())
    except ValueError:

        #not a number
        return

    #from Testing File.py
    #changed [Lock()] * SHARED_VALUES to a loop, the old way made 1 lock and put it in the list 5 times
    #also Testing File.py gave the semaphore philosophers the mutexes by mistake, this uses the right one
    if lock_type.get() == "Mutex":
        mutexes = [threading.Lock() for i in range(SHARED_VALUES)]
    else:
        mutexes = [threading.Semaphore(SHARED_LOCKS) for i in range(SHARED_VALUES)]

    run_Philosopher = [Philosopher(i, ITERATIONS, mutexes, SHARED_VALUES) for i in range(SHARED_VALUES)]

    tStart = time.time()
    for p in run_Philosopher:
        p.start()

    #added this, wait for everyone to finish before showing the results
    for p in run_Philosopher:
        p.join()
    tTotal = time.time() - tStart

    philosopher_list.delete(0, tk.END)
    for p in run_Philosopher:
        avg = sum(p.waitTimes) / len(p.waitTimes)
        philosopher_list.insert(tk.END, f"P{p.Name()} waited {avg:.2f}s on average")
    philosopher_list.insert(tk.END, f"total time: {tTotal:.2f}s")


#==================================================================================
#window
#==================================================================================

window = tk.Tk()
window.title("Process Simulator")

#make everything white even in dark mode, you can change this if you want, but it looks more neat this way imo
window.configure(bg="white")
window.option_add("*Background", "white")
window.option_add("*Foreground", "black")
window.option_add("*HighlightBackground", "white")
window.option_add("*insertBackground", "black")

#black border around the text boxes and list so they are easier to see
window.option_add("*Entry.highlightBackground", "black")
window.option_add("*Entry.highlightThickness", 1)
window.option_add("*Listbox.highlightBackground", "black")
window.option_add("*Listbox.highlightThickness", 1)
window.option_add("*Text.highlightBackground", "black")
window.option_add("*Text.highlightThickness", 1)

#one tab for each part of the project
tabs = ttk.Notebook(window)
tabs.pack()
sched_tab = tk.Frame(tabs)
bankers_tab = tk.Frame(tabs)
page_tab = tk.Frame(tabs)
philosophers_tab = tk.Frame(tabs)
tabs.add(sched_tab, text="CPU Scheduling")
tabs.add(bankers_tab, text="Banker's Algorithm")
tabs.add(page_tab, text="Page Replacement")
tabs.add(philosophers_tab, text="Dining Philosophers")

#memory allocation tab isn't here yet, waiting on the memory allocation code


#cpu scheduling tab
tk.Label(sched_tab, text="Arrival").grid(row=0, column=0)
arrival_box = tk.Entry(sched_tab, width=5)
arrival_box.grid(row=0, column=1)
tk.Label(sched_tab, text="Burst").grid(row=0, column=2)
burst_box = tk.Entry(sched_tab, width=5)
burst_box.grid(row=0, column=3)
tk.Label(sched_tab, text="Priority").grid(row=0, column=4)
priority_box = tk.Entry(sched_tab, width=5)
priority_box.grid(row=0, column=5)
tk.Button(sched_tab, text="Add", command=add_process).grid(row=0, column=6)
tk.Button(sched_tab, text="Random", command=add_random).grid(row=0, column=7)

process_list = tk.Listbox(sched_tab, height=8)
process_list.grid(row=1, column=0, columnspan=8, sticky="ew")
tk.Button(sched_tab, text="Remove Selected", command=remove_process).grid(row=2, column=0, columnspan=8)

algorithm = tk.StringVar(value="FCFS")

#only the ones that are done, sjf and mlfq aren't here yet, waiting on the sjf and mlfq code
tk.OptionMenu(sched_tab, algorithm, "FCFS", "Round Robin", "Priority (Non-preemptive)", "Priority (Preemptive)").grid(row=3, column=0, columnspan=4)
tk.Label(sched_tab, text="Quantum").grid(row=3, column=4)
quantum_box = tk.Entry(sched_tab, width=5)
quantum_box.insert(0, "2")
quantum_box.grid(row=3, column=5)
tk.Button(sched_tab, text="Run", command=run_clicked).grid(row=3, column=6, columnspan=2)

chart = tk.Canvas(sched_tab, width=800, height=100, bg="white")
chart.grid(row=4, column=0, columnspan=8)


#banker's algorithm tab
#one process per line, numbers split by spaces, the starting numbers are the example from the __main__ in Banker's.py
tk.Label(bankers_tab, text="Allocated").grid(row=0, column=0)
allocated_box = tk.Text(bankers_tab, width=15, height=8)
allocated_box.insert("1.0", "1 2 4\n2 4 2\n3 1 1")
allocated_box.grid(row=1, column=0)
tk.Label(bankers_tab, text="Max").grid(row=0, column=1)
max_box = tk.Text(bankers_tab, width=15, height=8)
max_box.insert("1.0", "4 3 6\n2 4 3\n3 4 3")
max_box.grid(row=1, column=1)

tk.Label(bankers_tab, text="Available").grid(row=2, column=0)
available_box = tk.Entry(bankers_tab, width=15)
available_box.insert(0, "5 3 1")
available_box.grid(row=2, column=1)

tk.Button(bankers_tab, text="Random", command=bankers_random).grid(row=3, column=0)
tk.Button(bankers_tab, text="Run", command=bankers_clicked).grid(row=3, column=1)
bankers_result = tk.Label(bankers_tab, text="")
bankers_result.grid(row=4, column=0, columnspan=2)


#page replacement tab
#the starting numbers are the example from the __main__ in PageReplacement.py
tk.Label(page_tab, text="Reference String").grid(row=0, column=0)
ref_box = tk.Entry(page_tab, width=30)
ref_box.insert(0, "1,2,4,6,2,4,5,2,4,1,0,2")
ref_box.grid(row=0, column=1)
tk.Label(page_tab, text="Max Frames").grid(row=0, column=2)
frames_box = tk.Entry(page_tab, width=5)
frames_box.insert(0, "5")
frames_box.grid(row=0, column=3)

page_algorithm = tk.StringVar(value="FIFO")

#only the ones that are done, lru and opt aren't here yet, waiting on the page replacement code
tk.OptionMenu(page_tab, page_algorithm, "FIFO").grid(row=0, column=4)
tk.Button(page_tab, text="Run", command=page_clicked).grid(row=0, column=5)

fault_chart = tk.Canvas(page_tab, width=800, height=210, bg="white")
fault_chart.grid(row=1, column=0, columnspan=6)


#dining philosophers tab
#the starting numbers are the ones from Testing File.py
tk.Label(philosophers_tab, text="Philosophers").grid(row=0, column=0)
philosophers_box = tk.Entry(philosophers_tab, width=5)
philosophers_box.insert(0, "5")
philosophers_box.grid(row=0, column=1)
tk.Label(philosophers_tab, text="Iterations").grid(row=0, column=2)
iterations_box = tk.Entry(philosophers_tab, width=5)
iterations_box.insert(0, "5")
iterations_box.grid(row=0, column=3)

lock_type = tk.StringVar(value="Mutex")
tk.Radiobutton(philosophers_tab, text="Mutex", variable=lock_type, value="Mutex").grid(row=1, column=0)
tk.Radiobutton(philosophers_tab, text="Semaphore", variable=lock_type, value="Semaphore").grid(row=1, column=1)
tk.Label(philosophers_tab, text="Semaphore Count").grid(row=1, column=2)
sem_count_box = tk.Entry(philosophers_tab, width=5)
sem_count_box.insert(0, "2")
sem_count_box.grid(row=1, column=3)

tk.Button(philosophers_tab, text="Run", command=philosophers_clicked).grid(row=2, column=0, columnspan=4)
philosopher_list = tk.Listbox(philosophers_tab, width=40, height=10)
philosopher_list.grid(row=3, column=0, columnspan=4)

window.mainloop()
