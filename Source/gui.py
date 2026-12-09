#gui for the process simulator
#run: python3 Source/gui.py

import tkinter as tk
from tkinter import ttk
import random
import queue
import threading
import time
import math
from collections import deque


#==================================================================================
#cpu scheduling tab
#==================================================================================

#[id, arrival, burst, priority]
processes = []
next_id = 1
colors = ["red", "orange", "yellow", "lightgreen", "lightblue", "violet"]

#all the text on the charts has fill="black", on a mac in dark mode it was white so you couldn't see it on the white background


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


#sjf, copied from schedule() in ShorestJobFirst.py
#changed it to use my lists instead of Process objects
#took out the time.sleep and the prints so the window doesn't freeze
#it saves (id, start, end) for each process so i can draw the chart
def sjf(process_set):
    ready_queue = []
    completed = []
    current_time = 0

    #sort processes by arrival time initially
    processes = sorted(process_set, key=lambda p: p[1])

    while processes or ready_queue:

        #add processes that have arrived to the ready queue
        while processes and processes[0][1] <= current_time:
            ready_queue.append(processes.pop(0))

        #if no process is ready, skip ahead to the next arrival
        if not ready_queue:
            current_time = processes[0][1]
            continue

        #select the process with the shortest burst time
        shortest_process = min(ready_queue, key=lambda p: p[2])
        ready_queue.remove(shortest_process)

        #added this line to save when the process starts and ends
        completed.append((shortest_process[0], current_time, current_time + shortest_process[2]))
        current_time += shortest_process[2]

    return completed


#preemptive sjf (shortest remaining time first)
#the preemptive part in MysteriousCactus-patch-1 doesn't run, so i wrote it from my sjf() above using the same idea as that branch:
#run the shortest one for 1 time unit, then check again in case something shorter showed up
#it uses how much burst time is left instead of the full burst time
def sjf_preemptive(process_set):
    ready_queue = []
    completed = []
    current_time = 0

    remainingBurstTime = {}
    for process in process_set:
        remainingBurstTime[process[0]] = process[2]

    #sort processes by arrival time initially
    processes = sorted(process_set, key=lambda p: p[1])

    while processes or ready_queue:

        #add processes that have arrived to the ready queue
        while processes and processes[0][1] <= current_time:
            ready_queue.append(processes.pop(0))

        #if no process is ready, skip ahead to the next arrival
        if not ready_queue:
            current_time = processes[0][1]
            continue

        #select the process with the shortest burst time left
        shortest_process = min(ready_queue, key=lambda p: remainingBurstTime[p[0]])

        #if the same process ran last it just makes the last bar longer instead of drawing a bunch of tiny bars
        if completed and completed[-1][0] == shortest_process[0] and completed[-1][2] == current_time:
            completed[-1] = (shortest_process[0], completed[-1][1], current_time + 1)
        else:
            completed.append((shortest_process[0], current_time, current_time + 1))

        current_time += 1
        remainingBurstTime[shortest_process[0]] -= 1

        #process finished
        if remainingBurstTime[shortest_process[0]] <= 0:
            ready_queue.remove(shortest_process)

    return completed


#mlfq, copied from MLFQ.py
#took out the threads, the RoundRobin threads still have time.sleep in them so the window froze
#also when a queue stopped early the threads that didn't finish waited forever, so it never ended with the example in MLFQ.py
#before it had 2 copies of every process (the thread one and the normal one) and changed both, now there's just 1
#changed setPriority(), lowerArrival() and lowerBurstTime() to just change the number
#changed it so a process can't run before it arrives, before the round robin queues ignored arrival time
#so the waiting times came out negative
#took out the prints
#this class just holds the numbers that MLFQ.py changes on each process
class MLFQProcess:
    def __init__(self, ID, BurstTime, Priority, Arrival):
        self.ID = ID
        self.BurstTime = BurstTime
        self.Priority = Priority
        self.Arrival = Arrival
        self.remainingBurstTime = BurstTime
        self.runtime = 0


#copied from runThread() in MLFQ.py
def mlfq(process_set, runtime):
    rList = []
    process_queue = []
    trackTime = 0
    for process in process_set:
        process_queue.append(MLFQProcess(process[0], process[2], process[3], process[1]))

    sets = mlfq_sort(process_queue)
    while (len(sets[0]) + len(sets[1]) + len(sets[2])) > 0:
        roundStart = trackTime

        #high priority queue
        exeTime = mlfq_round_robin(sets[0], 2, runtime, rList, trackTime, 0)
        trackTime += exeTime
        sets = mlfq_update(sets, 0, exeTime)

        #mid priority queue
        exeTime = mlfq_round_robin(sets[1], 4, runtime, rList, trackTime, 1)
        trackTime += exeTime
        sets = mlfq_update(sets, 1, exeTime)

        #low priority queue
        exeTime = mlfq_low_queue(sets[2], runtime, rList, trackTime)
        trackTime += exeTime
        sets = mlfq_update(sets, 2, exeTime)

        #added this, if none of the queues ran anything then nothing has arrived yet, so it skips ahead to the next arrival
        if trackTime == roundStart and (len(sets[0]) + len(sets[1]) + len(sets[2])) > 0:
            wait = min(p.Arrival for s in sets for p in s)
            trackTime += wait
            for s in sets:
                for p in s:
                    p.Arrival -= wait

    #added this, MLFQ.py gives [start, id, end, queue] and my chart uses (id, start, end)
    #it also skips the ones that are 0 long since there's nothing to draw
    slices = []
    for r in rList:
        if r[2] > r[0]:
            slices.append((r[1], r[0], r[2]))
    return slices


#copied from __updateProcesses__() in MLFQ.py
def mlfq_update(process_set, queue, exeTime):
    num1 = 0
    num2 = 1

    if queue == 0:
        num1 = 2
    elif queue == 1:
        num2 = 2

    for p in process_set[num1]:
        p.Priority += 1
        if p.Arrival < exeTime:
            p.Arrival = 0
        else:
            p.Arrival -= exeTime

    for p in process_set[num2]:
        p.Priority += 1
        if p.Arrival < exeTime:
            p.Arrival = 0
        else:
            p.Arrival -= exeTime

    process_queue = process_set[0] + process_set[1] + process_set[2]
    return mlfq_sort(process_queue)


#copied from __sort__() in MLFQ.py
#sorts the processes into 3 queues based on priority
def mlfq_sort(process_set):
    process_set.sort(key=lambda x: x.Priority)
    LowerParse = int(len(process_set) / 3)
    UpperParse = int((len(process_set) * 2) / 3)
    sets = []
    sets.append(process_set[UpperParse:len(process_set)])
    sets.append(process_set[LowerParse:UpperParse])
    sets.append(process_set[0:LowerParse])
    sets[0].sort(key=lambda x: x.Arrival)
    sets[1].sort(key=lambda x: x.Arrival)
    sets[2].sort(key=lambda x: x.Arrival)
    return sets


#copied from __runRobinThread__() in MLFQ.py
def mlfq_round_robin(process_set, quantum, runtime, rList, trackTime, prio):
    ready_queue = deque()
    processesRan = []
    initlen = len(process_set)

    for process in process_set:
        process.remainingBurstTime = process.BurstTime
        ready_queue.append(process)

    trackedTime = 0

    while ready_queue and trackedTime < runtime:

        #added this, if nothing in this queue has arrived yet it stops, so it doesn't run a process before it arrives
        if all(p.Arrival > 0 for p in ready_queue):
            break

        process = ready_queue.popleft()
        process_set.pop(0)

        #added this, if this one hasn't arrived yet it goes to the back of the line
        if process.Arrival > 0:
            ready_queue.append(process)
            process_set.append(process)
            continue

        processesRan.append(process)

        exeTime = min(quantum, process.remainingBurstTime, (runtime - trackedTime))
        trackedTime += exeTime

        rList.append([trackTime, process.ID, trackTime + exeTime, prio])
        trackTime += exeTime

        process.remainingBurstTime -= exeTime
        process.BurstTime -= exeTime

        if process.remainingBurstTime > 0:
            ready_queue.append(process)
            process_set.append(process)

        #this was 2 loops before (one for the thread copies and one for the normal ones), now there's only 1 copy so it's 1 loop
        for p in process_set:
            if p.Arrival < exeTime:
                p.Arrival = 0
            else:
                p.Arrival -= exeTime

    if len(processesRan) >= initlen:
        for i in range(len(process_set)):
            if process_set[i].Priority > 0:
                process_set[i].Priority -= 1
    else:
        for i in range(len(process_set)):
            if i < len(processesRan) - 1:
                process_set[i].Priority += 1
            else:
                process_set[i].Priority -= 1

    return trackedTime


#copied from __runLowQueue__() in MLFQ.py
def mlfq_low_queue(process_set, runtime, rList, trackTime):
    run_queue = []
    trackedTime = 0

    for process in process_set:
        process.remainingBurstTime = process.BurstTime
        process.runtime = runtime
        run_queue.append(process)

    while not (len(process_set) == 0) and trackedTime < runtime:
        process = run_queue.pop(0)
        process_set.pop(0)
        requeueProcess = False

        if process.Priority > 0:
            process.Priority -= 2

        if process.Arrival < process.runtime:

            #burst time and arrival time is less than runtime
            if process.remainingBurstTime < (process.runtime - process.Arrival):
                exetime = process.remainingBurstTime + process.Arrival
                process.remainingBurstTime = 0
                process.BurstTime = 0

            #arrival time is less than runtime, but only some of the burst time can run
            else:
                exetime = process.runtime
                process.remainingBurstTime -= process.runtime - process.Arrival
                process.BurstTime -= process.runtime - process.Arrival
                requeueProcess = True

        #arrival time is greater than runtime
        else:
            exetime = process.runtime
            requeueProcess = True

        #fixed this, it said rList[2].append() which put it inside the 3rd slice instead of adding a new one
        #changed this too, the time before the process arrives is idle, so the bar starts when it arrives
        #and if it doesn't arrive before the runtime is up it doesn't get a bar, because it didn't run
        if process.Arrival < exetime:
            rList.append([trackTime + process.Arrival, process.ID, trackTime + exetime, 2])
        trackTime += exetime

        if requeueProcess:
            run_queue.insert(0, process)
            process_set.insert(0, process)

        #this was 2 loops before too, now it's 1
        for p in process_set:
            p.runtime -= exetime
            p.Priority += 1
            if p.Arrival < exetime:
                p.Arrival = 0
            else:
                p.Arrival -= exetime

        trackedTime += exetime

    return trackedTime


def run_clicked():
    if algorithm.get() == "FCFS":
        slices = fcfs(processes)
    elif algorithm.get() == "Round Robin":
        slices = round_robin(processes, int(quantum_box.get()))
    elif algorithm.get() == "Priority (Non-preemptive)":
        slices = priority(processes, False)
    elif algorithm.get() == "Priority (Preemptive)":
        slices = priority(processes, True)
    elif algorithm.get() == "SJF (Non-preemptive)":
        slices = sjf(processes)
    elif algorithm.get() == "SJF (Preemptive)":
        slices = sjf_preemptive(processes)
    elif algorithm.get() == "MLFQ":

        #mlfq doesn't use the quantum box, MLFQ.py uses 2 and 4 for its queues, 12 is the runtime from the example in MLFQ.py
        slices = mlfq(processes, 12)
    draw_chart(slices)

    #added this, shows the completion, turnaround and waiting times under the chart
    times = get_times(processes, slices)
    show_times(times)
    draw_times(times)
    draw_compare(algorithm.get())


#bar graph comparing the average waiting time of every algorithm for the same processes
#the one you picked is orange
def draw_compare(selected):
    compare_chart.delete("all")
    if not processes:
        return

    quantum = int(quantum_box.get())
    results = []
    results.append(("FCFS", fcfs(processes)))
    results.append(("SJF (Non-preemptive)", sjf(processes)))
    results.append(("SJF (Preemptive)", sjf_preemptive(processes)))
    results.append(("Round Robin", round_robin(processes, quantum)))
    results.append(("Priority (Non-preemptive)", priority(processes, False)))
    results.append(("Priority (Preemptive)", priority(processes, True)))
    results.append(("MLFQ", mlfq(processes, 12)))

    averages = []
    for name, slices in results:
        times = get_times(processes, slices)
        averages.append((name, sum(t[5] for t in times) / len(times)))

    compare_chart.create_text(200, 15, text="average waiting time for each algorithm", fill="black")
    biggest = max(max(a[1] for a in averages), 1)
    for i in range(len(averages)):
        y = 40 + i * 60
        width = averages[i][1] / biggest * 300
        color = "orange" if averages[i][0] == selected else "lightblue"
        compare_chart.create_text(15, y, text=averages[i][0], anchor="w", fill="black")
        compare_chart.create_rectangle(15, y + 10, 15 + width, y + 32, fill=color)
        compare_chart.create_text(25 + width, y + 21, text=f"{averages[i][1]:.2f}", anchor="w", fill="black")


#works out the times for each process from the chart
#completion = when it finishes, turnaround = completion - arrival, waiting = turnaround - burst
def get_times(process_set, slices):
    times = []
    for process in sorted(process_set, key=lambda x: x[0]):
        completion = 0
        for pid, start, end in slices:
            if pid == process[0] and end > completion:
                completion = end
        turnaround = completion - process[1]
        waiting = turnaround - process[2]

        #[id, arrival, burst, completion, turnaround, waiting]
        times.append([process[0], process[1], process[2], completion, turnaround, waiting])
    return times


#puts the times in the table and the averages under it
def show_times(times):
    for row in times_table.get_children():
        times_table.delete(row)
    if not times:
        averages_label.config(text="")
        return

    for t in times:
        times_table.insert("", tk.END, values=(f"P{t[0]}", t[1], t[2], t[3], t[4], t[5]))

    avg_turnaround = sum(t[4] for t in times) / len(times)
    avg_waiting = sum(t[5] for t in times) / len(times)
    averages_label.config(text=f"average turnaround time: {avg_turnaround:.2f}     average waiting time: {avg_waiting:.2f}")


#bar graph of the waiting and turnaround time for each process
def draw_times(times):
    times_chart.delete("all")
    if not times:
        return

    biggest = max(max(t[4] for t in times), 1)
    width = 700 / len(times)

    #legend
    times_chart.create_rectangle(560, 8, 575, 20, fill="lightblue")
    times_chart.create_text(625, 14, text="waiting time", fill="black")
    times_chart.create_rectangle(560, 26, 575, 38, fill="orange")
    times_chart.create_text(633, 32, text="turnaround time", fill="black")

    for i in range(len(times)):
        x = 60 + i * width
        bar = min(width / 3, 40)
        waiting_height = max(times[i][5], 0) / biggest * 120
        turnaround_height = times[i][4] / biggest * 120

        times_chart.create_rectangle(x, 170 - waiting_height, x + bar, 170, fill="lightblue")
        times_chart.create_text(x + bar / 2, 162 - waiting_height, text=times[i][5], fill="black")
        times_chart.create_rectangle(x + bar, 170 - turnaround_height, x + bar * 2, 170, fill="orange")
        times_chart.create_text(x + bar * 1.5, 162 - turnaround_height, text=times[i][4], fill="black")
        times_chart.create_text(x + bar, 182, text=f"P{times[i][0]}", fill="black")

    times_chart.create_line(50, 170, 780, 170)


def draw_chart(slices):
    chart.delete("all")
    if not slices:
        return
    scale = 760 / slices[-1][2]
    for pid, start, end in slices:
        chart.create_rectangle(20 + start * scale, 20, 20 + end * scale, 70, fill=colors[pid % len(colors)])
        chart.create_text(20 + (start + end) / 2 * scale, 45, text=f"P{pid}", fill="black")
        chart.create_text(20 + start * scale, 80, text=start, fill="black")
    chart.create_text(780, 80, text=slices[-1][2], fill="black")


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

    draw_need(allocated, maxRes)
    draw_sequence(order, allocated, available, safe)


#draws the need table, need = max - allocated, same as the need list in bankers()
def draw_need(allocated, maxRes):
    need_chart.delete("all")
    need_chart.create_text(170, 15, text="need = max - allocated", fill="black")
    resources = len(allocated[0])
    cell = 50
    left = 170 - (resources + 1) * cell / 2

    #header row
    need_chart.create_rectangle(left, 30, left + cell, 55, fill="lightblue")
    need_chart.create_text(left + cell / 2, 42, text="", fill="black")
    for r in range(resources):
        x = left + (r + 1) * cell
        need_chart.create_rectangle(x, 30, x + cell, 55, fill="lightblue")
        need_chart.create_text(x + cell / 2, 42, text=f"R{r}", fill="black")

    for p in range(len(allocated)):
        y = 55 + p * 25
        need_chart.create_rectangle(left, y, left + cell, y + 25, fill="lightblue")
        need_chart.create_text(left + cell / 2, y + 12, text=f"P{p}", fill="black")
        for r in range(resources):
            x = left + (r + 1) * cell
            need_chart.create_rectangle(x, y, x + cell, y + 25, fill="white")
            need_chart.create_text(x + cell / 2, y + 12, text=maxRes[p][r] - allocated[p][r], fill="black")


#draws the order the processes finish in, with how much is available after each one gives its resources back
def draw_sequence(order, allocated, available, safe):
    sequence_chart.delete("all")
    sequence_chart.create_text(400, 12, text="safe sequence (the numbers under each box are what's available after it finishes)", fill="black")

    boxes = ["start"] + [f"P{p}" for p in order]
    if not safe:
        boxes.append("deadlock")
    width = min(100, 740 / len(boxes))

    avail = list(available)
    for i in range(len(boxes)):
        x = 20 + i * (width + 10)
        if boxes[i] == "deadlock":
            color = "red"
        elif boxes[i] == "start":
            color = "white"
        else:
            color = "lightgreen"

            #this process gives back what it had, same as the available line in bankers()
            avail = [a + b for a, b in zip(avail, allocated[order[i - 1]])]

        sequence_chart.create_rectangle(x, 35, x + width, 75, fill=color)
        sequence_chart.create_text(x + width / 2, 55, text=boxes[i], fill="black")
        if boxes[i] != "deadlock":
            sequence_chart.create_text(x + width / 2, 90, text=" ".join(str(a) for a in avail), fill="black")
        if i > 0:
            sequence_chart.create_line(x - 10, 55, x, 55, arrow=tk.LAST)


#==================================================================================
#page replacement tab
#nothing to wait on, PageReplacement.py is done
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


#lru, copied from PageReplacement.py (Page-Replacement branch)
#fixed how it finds the last time a page was used, it went forwards from the start of the string
#so it found the first time a page was used instead of the last time, now it goes backwards from the page before this one
def LRU(refString: str, numFrames: int, numPages: int):
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0

    for page, i in zip(refStringInt, range(len(refStringInt))):

        if not pageTable.getValidBit(page):
            numFaults += 1
            disk.setItem(page, False)

            if any(frameTable):
                frameidx = frameTable.getNextAvailable()
                frameTable.setFrame(frameidx, False)

                pageTable.setFrame(page, frameidx)
                pageTable.setValidBit(page, True)

            else:

                #find victim, lru version
                activePages = []
                lastUsed = []

                #search page table
                for j in range(numPages):

                    #currently assigned to a frame
                    if pageTable.getValidBit(j):
                        activePages.append(j)
                        cnt = 0

                        #search from i backwards to find last use
                        for pp in refStringInt[i - 1::-1]:
                            if not pp == j:
                                cnt += 1
                            elif pp == j:
                                lastUsed.append(cnt)
                                break

                #victim is the highest count
                victim = activePages[lastUsed.index(max(lastUsed))]

                disk.setItem(victim, True)

                frame = pageTable.getFrame(victim)
                pageTable.setFrame(victim, -1)
                pageTable.setValidBit(victim, False)

                pageTable.setValidBit(page, True)
                pageTable.setFrame(page, frame)

        else:
            continue

    return numFaults


#opt, copied from PageReplacement.py (Page-Replacement branch)
#fixed 2 things:
#if a page never gets used again it didn't get a count, so activePages and lastUsed didn't line up and it picked the wrong page
#now it gets the biggest count so it gets picked first
#took out the "if not lastUsed: break" because that stopped the whole loop and skipped the rest of the string
def OPT(refString: str, numFrames: int, numPages: int):
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0

    for page, i in zip(refStringInt, range(len(refStringInt))):

        if not pageTable.getValidBit(page):
            numFaults += 1
            disk.setItem(page, False)

            if any(frameTable):
                frameidx = frameTable.getNextAvailable()
                frameTable.setFrame(frameidx, False)

                pageTable.setFrame(page, frameidx)
                pageTable.setValidBit(page, True)

            else:

                #find victim, opt version
                activePages = []
                lastUsed = []

                #search page table
                for j in range(numPages):

                    #currently assigned to a frame
                    if pageTable.getValidBit(j):
                        activePages.append(j)
                        cnt = 0
                        found = False
                        for pp in refStringInt[i::1]:
                            if not pp == j:
                                cnt += 1
                            elif pp == j:
                                lastUsed.append(cnt)
                                found = True
                                break

                        #added this, the page doesn't get used again
                        if not found:
                            lastUsed.append(len(refStringInt))

                #victim is the highest count
                victim = activePages[lastUsed.index(max(lastUsed))]

                disk.setItem(victim, True)

                frame = pageTable.getFrame(victim)
                pageTable.setFrame(victim, -1)
                pageTable.setValidBit(victim, False)

                pageTable.setValidBit(page, True)
                pageTable.setFrame(page, frame)

        else:
            continue

    return numFaults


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
        elif page_algorithm.get() == "LRU":
            faults.append(LRU(refString, i, numPages))
        elif page_algorithm.get() == "OPT":
            faults.append(OPT(refString, i, numPages))
    draw_faults(faults)
    draw_page_compare(refString, maxFrames, numPages)
    draw_steps(refString, maxFrames, page_algorithm.get())


#line graph with all 3 algorithms so you can see which one has the fewest faults
def draw_page_compare(refString, maxFrames, numPages):
    page_compare_chart.delete("all")
    page_compare_chart.create_text(210, 15, text="page faults for each algorithm", fill="black")

    lines = [("FIFO", FIFO, "red"), ("LRU", LRU, "blue"), ("OPT", OPT, "green")]
    allFaults = []
    for name, function, color in lines:
        allFaults.append([function(refString, i, numPages) for i in range(1, maxFrames + 1)])
    biggest = max(max(f) for f in allFaults)

    #axes
    page_compare_chart.create_line(40, 380, 400, 380)
    page_compare_chart.create_line(40, 380, 40, 60)
    page_compare_chart.create_text(220, 400, text="number of frames", fill="black")
    page_compare_chart.create_text(20, 220, text="faults", angle=90, fill="black")

    step = 340 / max(maxFrames - 1, 1)
    for k in range(len(lines)):
        name, function, color = lines[k]
        points = []
        for i in range(maxFrames):
            x = 50 + i * step
            y = 380 - allFaults[k][i] / biggest * 300
            points.append((x, y))
            page_compare_chart.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline=color)
        for i in range(1, len(points)):
            page_compare_chart.create_line(points[i - 1][0], points[i - 1][1], points[i][0], points[i][1], fill=color, width=2)

        #legend
        page_compare_chart.create_line(300, 35 + k * 15, 320, 35 + k * 15, fill=color, width=2)
        page_compare_chart.create_text(328, 35 + k * 15, text=name, anchor="w", fill="black")

    for i in range(maxFrames):
        page_compare_chart.create_text(50 + i * step, 390, text=i + 1, fill="black")


#this one is mine, the page replacement code only gives back the number of faults
#so i made this to show what's in each frame after every page, it uses the same rules as FIFO, LRU and OPT
#and i checked it gets the same number of faults as them
def page_steps(refString, numFrames, algorithm):
    pages = [int(x) for x in refString.split(",")]
    frames = []
    order = []
    steps = []

    for i in range(len(pages)):
        page = pages[i]
        fault = page not in frames

        if fault:
            if len(frames) < numFrames:
                frames.append(page)
            else:
                if algorithm == "FIFO" or algorithm == "LRU":

                    #fifo: oldest page loaded, lru: page used the longest time ago
                    victim = order[0]
                else:

                    #opt: page that won't be used for the longest time
                    victim = frames[0]
                    farthest = -1
                    for f in frames:
                        if f in pages[i + 1:]:
                            nextUse = pages[i + 1:].index(f)
                        else:
                            nextUse = len(pages)
                        if nextUse > farthest:
                            farthest = nextUse
                            victim = f
                frames[frames.index(victim)] = page
                order.remove(victim)
            order.append(page)
        elif algorithm == "LRU":

            #lru moves a page to the back every time it gets used
            order.remove(page)
            order.append(page)

        steps.append((list(frames), fault))
    return steps


#draws what's in each frame after every page, the red columns are page faults
def draw_steps(refString, numFrames, algorithm):
    steps_chart.delete("all")
    pages = [int(x) for x in refString.split(",")]
    steps = page_steps(refString, numFrames, algorithm)

    cell = min(40, 740 / len(pages))
    height = min(28, 150 / numFrames)
    steps_chart.create_text(400, 12, text=f"{algorithm} with {numFrames} frames (red = page fault)", fill="black")

    for i in range(len(pages)):
        x = 30 + i * cell
        frames, fault = steps[i]
        steps_chart.create_text(x + cell / 2, 35, text=pages[i], fill="black")
        for f in range(numFrames):
            y = 50 + f * height
            color = "#ffcccc" if fault else "white"
            steps_chart.create_rectangle(x, y, x + cell, y + height, fill=color)
            if f < len(frames):
                steps_chart.create_text(x + cell / 2, y + height / 2, text=frames[f], fill="black")
        if fault:
            steps_chart.create_text(x + cell / 2, 60 + numFrames * height, text="F", fill="red")


def draw_faults(faults):
    fault_chart.delete("all")
    if not faults or max(faults) == 0:
        return
    width = 760 / len(faults)
    for i in range(len(faults)):
        x = 20 + i * width
        height = faults[i] / max(faults) * 140
        fault_chart.create_rectangle(x + 5, 170 - height, x + width - 5, 170, fill="lightblue")
        fault_chart.create_text(x + width / 2, 160 - height, text=faults[i], fill="black")
        fault_chart.create_text(x + width / 2, 182, text=i + 1, fill="black")
    fault_chart.create_text(400, 200, text="number of frames (the number on top is the page faults)", fill="black")


#==================================================================================
#dining philosophers tab
#==================================================================================

#Philosopher copied from Philosopher.py (Process-Synchronization branch)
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


#run function for dining philosophers, there wasn't one in Process-Synchronization so i made it from the setup in Testing File.py
#it runs all the philosophers and gives back each one's wait times and the total time
def run_philosophers(SHARED_VALUES, ITERATIONS, use_semaphore, SHARED_LOCKS):

    #changed [Lock()] * SHARED_VALUES to a loop, the old way made 1 lock and put it in the list 5 times
    #also Testing File.py gave the semaphore philosophers the mutexes by mistake, this uses the right one
    if use_semaphore:
        mutexes = [threading.Semaphore(SHARED_LOCKS) for i in range(SHARED_VALUES)]
    else:
        mutexes = [threading.Lock() for i in range(SHARED_VALUES)]

    run_Philosopher = [Philosopher(i, ITERATIONS, mutexes, SHARED_VALUES) for i in range(SHARED_VALUES)]

    tStart = time.time()
    for p in run_Philosopher:
        p.start()

    #added this, wait for everyone to finish before giving back the results
    for p in run_Philosopher:
        p.join()
    tTotal = time.time() - tStart

    waitTimes = []
    for p in run_Philosopher:
        waitTimes.append(p.waitTimes)
    return waitTimes, tTotal


def philosophers_clicked():
    try:
        SHARED_VALUES = int(philosophers_box.get())
        ITERATIONS = int(iterations_box.get())
        SHARED_LOCKS = int(sem_count_box.get())
    except ValueError:

        #not a number
        return

    waitTimes, tTotal = run_philosophers(SHARED_VALUES, ITERATIONS, lock_type.get() == "Semaphore", SHARED_LOCKS)

    philosopher_list.delete(0, tk.END)
    for i in range(len(waitTimes)):
        avg = sum(waitTimes[i]) / len(waitTimes[i])
        philosopher_list.insert(tk.END, f"P{i} waited {avg:.2f}s on average")
    philosopher_list.insert(tk.END, f"total time: {tTotal:.2f}s")

    averages = [sum(w) / len(w) for w in waitTimes]
    draw_round_table(averages)
    draw_waits(averages)


#draws the philosophers sitting around the table with a chopstick between each of them
#the number next to each one is how long it waited on average
def draw_round_table(averages):
    table_chart.delete("all")
    count = len(averages)
    centerX = 180
    centerY = 170
    table_chart.create_oval(centerX - 65, centerY - 65, centerX + 65, centerY + 65, fill="burlywood")
    table_chart.create_text(centerX, centerY, text="table", fill="black")

    for i in range(count):
        angle = 2 * math.pi * i / count - math.pi / 2
        x = centerX + 110 * math.cos(angle)
        y = centerY + 110 * math.sin(angle)
        table_chart.create_oval(x - 22, y - 22, x + 22, y + 22, fill=colors[i % len(colors)])
        table_chart.create_text(x, y, text=f"P{i}", fill="black")
        table_chart.create_text(centerX + 150 * math.cos(angle), centerY + 150 * math.sin(angle), text=f"{averages[i]:.2f}s", fill="black")

        #chopstick between this philosopher and the next one
        between = angle + math.pi / count
        table_chart.create_line(centerX + 72 * math.cos(between), centerY + 72 * math.sin(between),
                                centerX + 98 * math.cos(between), centerY + 98 * math.sin(between), width=4, fill="saddlebrown")


#bar graph of how long each philosopher waited on average
def draw_waits(averages):
    waits_chart.delete("all")
    waits_chart.create_text(400, 12, text="average wait time for each philosopher (seconds)", fill="black")
    biggest = max(max(averages), 0.001)
    width = 740 / len(averages)
    for i in range(len(averages)):
        x = 30 + i * width
        height = averages[i] / biggest * 110
        waits_chart.create_rectangle(x + 5, 145 - height, x + width - 5, 145, fill=colors[i % len(colors)])
        waits_chart.create_text(x + width / 2, 137 - height, text=f"{averages[i]:.2f}", fill="black")
        waits_chart.create_text(x + width / 2, 157, text=f"P{i}", fill="black")


#==================================================================================
#memory allocation tab
#nothing to wait on, MemoryAllocation.py is done
#==================================================================================

#memory allocation, copied from Allocate() in MemoryAllocation.py (Memory-Allocation branch)
#changed it to a function and to use [id, memory] lists instead of Process objects
#it copies Partitions first so i still have the starting sizes for drawing
#took out the prints
#mode: 1 = first fit, 2 = best fit, 3 = worst fit
def memory_allocation(Partitions, Memory, mode):
    Partitions = list(Partitions)
    Allocation = [[] for i in range(len(Partitions))]
    tooBig = []

    for i in range(len(Memory)):

        #first fit
        if mode == 1:
            j = 0

            #switched the order here, it checked the partition before checking j was still in the list so it crashed when nothing fit
            while j < len(Partitions) and Memory[i][1] > Partitions[j]:
                j += 1
            if j < len(Partitions):
                Allocation[j].append(Memory[i])
                Partitions[j] -= Memory[i][1]
            else:
                tooBig.append(Memory[i])

        #best fit
        elif mode == 2:

            #if j stays -1 then it couldn't be allocated
            j = -1

            #changed this, it started at the process size so it only picked partitions that had less left over than the process size
            min = 999999999
            for k in range(len(Partitions)):
                difference = Partitions[k] - Memory[i][1]
                if difference >= 0 and difference < min:
                    min = difference
                    j = k
            if not j == -1:
                Allocation[j].append(Memory[i])
                Partitions[j] -= Memory[i][1]
            else:
                tooBig.append(Memory[i])

        #worst fit
        else:
            j = -1

            #changed this from 0 to -1, so a process that fits exactly still gets allocated
            max = -1
            for k in range(len(Partitions)):
                difference = Partitions[k] - Memory[i][1]
                if difference > max:
                    max = difference
                    j = k
            if not j == -1:
                Allocation[j].append(Memory[i])
                Partitions[j] -= Memory[i][1]
            else:
                tooBig.append(Memory[i])

    rList = []
    rList.append(Allocation)
    rList.append(tooBig)
    return rList


def memory_clicked():
    try:
        partitions = [int(x) for x in partitions_box.get().split(",")]
        sizes = [int(x) for x in memory_box.get().split(",")]
    except ValueError:

        #not a number
        return

    #processes are numbered in the order they were typed
    memory = []
    for i in range(len(sizes)):
        memory.append([i + 1, sizes[i]])

    modes = {"First Fit": 1, "Best Fit": 2, "Worst Fit": 3}
    result = memory_allocation(partitions, memory, modes[memory_mode.get()])
    draw_memory(partitions, result[0], result[1])
    draw_memory_compare(partitions, memory, memory_mode.get())


#bar graph comparing how much memory first, best and worst fit use with the same numbers
#the one you picked is orange
def draw_memory_compare(partitions, memory, selected):
    memory_compare_chart.delete("all")
    memory_compare_chart.create_text(210, 15, text="memory used by each fit (out of the total)", fill="black")
    total = sum(partitions)
    modes = [("First Fit", 1), ("Best Fit", 2), ("Worst Fit", 3)]

    for i in range(len(modes)):
        name, mode = modes[i]
        result = memory_allocation(partitions, memory, mode)
        used = sum(p[1] for block in result[0] for p in block)
        y = 50 + i * 80
        width = used / total * 300
        color = "orange" if name == selected else "lightblue"

        memory_compare_chart.create_text(20, y, text=name, anchor="w", fill="black")
        memory_compare_chart.create_rectangle(20, y + 10, 320, y + 35, fill="white")
        memory_compare_chart.create_rectangle(20, y + 10, 20 + width, y + 35, fill=color)
        memory_compare_chart.create_text(330, y + 22, text=f"{used / total * 100:.0f}%", anchor="w", fill="black")
        memory_compare_chart.create_text(20, y + 48, text=f"{len(result[1])} process(es) didn't fit", anchor="w", fill="black")


#each partition is a bar, the colored parts are the processes in it and the white part is what's left
def draw_memory(partitions, allocation, tooBig):
    memory_chart.delete("all")
    scale = 650 / max(partitions)
    for i in range(len(partitions)):
        y = 15 + i * 40
        memory_chart.create_text(60, y + 15, text=f"block {i + 1} ({partitions[i]})", fill="black")
        x = 120
        for process in allocation[i]:
            width = process[1] * scale
            memory_chart.create_rectangle(x, y, x + width, y + 30, fill=colors[process[0] % len(colors)])
            memory_chart.create_text(x + width / 2, y + 15, text=f"P{process[0]}", fill="black")
            x += width
        memory_chart.create_rectangle(x, y, 120 + partitions[i] * scale, y + 30, fill="white")

    if tooBig:
        text = "couldn't fit: " + ", ".join(f"P{p[0]} ({p[1]})" for p in tooBig)
    else:
        text = "everything fit"
    memory_chart.create_text(400, 30 + len(partitions) * 40, text=text, fill="black")


#==================================================================================
#disk scheduling tab
#nothing to wait on, DiskScheduling.py is done
#==================================================================================

#DiskScheduler, FCFS, SSTF, SCAN, CSCAN, LOOK and CLOOK copied from DiskScheduling.py (Disk-Scheduling branch)
#didn't really change anything, they don't use threads or sleep so they work as is
#took out report() because the gui shows the path and the numbers instead of printing them
class DiskScheduler:
    name = "Base"

    def __init__(self, requests, head, disk_size=200, direction="up"):
        self.requests = list(requests)
        self.head = head
        self.disk_size = disk_size
        self.direction = direction

    def schedule(self):
        raise NotImplementedError

    def total_movement(self):
        current = self.head
        total = 0
        for cylinder in self.schedule():
            total += abs(cylinder - current)
            current = cylinder
        return total

    def average_seek(self):
        return self.total_movement() / len(self.requests)


class FCFS(DiskScheduler):
    name = "FCFS"

    def schedule(self):
        #serve requests in the order they arrived
        return list(self.requests)


class SSTF(DiskScheduler):
    name = "SSTF"

    def schedule(self):
        current = self.head
        allRequests = list(self.requests)
        order = []

        while allRequests:
            closest = min(allRequests, key=lambda x: abs(x - current))
            order.append(closest)
            allRequests.remove(closest)
            current = closest

        return order


class SCAN(DiskScheduler):
    name = "SCAN"

    def schedule(self):
        last_cylinder = self.disk_size - 1
        first_cylinder = 0
        direct = self.direction

        if direct == "up":
            up_requests = sorted([r for r in self.requests if r >= self.head])
            up_requests2 = sorted([r for r in self.requests if r < self.head], reverse=True)
            if up_requests2:
                return up_requests + [last_cylinder] + up_requests2
            return up_requests

        if direct == "down":
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            down_requests2 = sorted([r for r in self.requests if r > self.head])
            if down_requests2:
                return down_requests + [first_cylinder] + down_requests2
            return down_requests


class CSCAN(DiskScheduler):
    name = "CSCAN"

    def schedule(self):
        last_cylinder = self.disk_size - 1
        first_cylinder = 0
        direct = self.direction

        if direct == "up":
            up_requests = sorted([r for r in self.requests if r >= self.head])
            down_requests = sorted([r for r in self.requests if r < self.head])
            if down_requests:
                return up_requests + [last_cylinder] + [first_cylinder] + down_requests
            return up_requests

        if direct == "down":
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            up_requests = sorted([r for r in self.requests if r > self.head], reverse=True)
            if up_requests:
                return down_requests + [first_cylinder] + [last_cylinder] + up_requests
            return down_requests


class LOOK(DiskScheduler):
    name = "LOOK"

    def schedule(self):
        direct = self.direction

        if direct == "up":
            up_requests = sorted([r for r in self.requests if r >= self.head])
            up_requests2 = sorted([r for r in self.requests if r < self.head], reverse=True)
            return up_requests + up_requests2

        if direct == "down":
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            down_requests2 = sorted([r for r in self.requests if r > self.head])
            return down_requests + down_requests2


class CLOOK(DiskScheduler):
    name = "CLOOK"

    def schedule(self):
        direct = self.direction

        if direct == "up":
            up_requests = sorted([r for r in self.requests if r >= self.head])
            down_requests = sorted([r for r in self.requests if r < self.head])
            return up_requests + down_requests

        if direct == "down":
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            up_requests = sorted([r for r in self.requests if r > self.head], reverse=True)
            return down_requests + up_requests


def disk_clicked():
    try:
        requests = [int(x) for x in requests_box.get().split(",")]
        head = int(head_box.get())
        disk_size = int(disk_size_box.get())
    except ValueError:

        #not a number
        return

    algorithms = {"FCFS": FCFS, "SSTF": SSTF, "SCAN": SCAN, "CSCAN": CSCAN, "LOOK": LOOK, "CLOOK": CLOOK}
    scheduler = algorithms[disk_algorithm.get()](requests, head, disk_size, direction.get())

    path = [head] + scheduler.schedule()
    disk_result.config(text=f"total head movement: {scheduler.total_movement()}   average seek: {scheduler.average_seek():.2f}")
    draw_disk(path, disk_size)
    draw_disk_compare(requests, head, disk_size, direction.get(), disk_algorithm.get())


#bar graph comparing the total head movement of all 6 algorithms, less is better
#the one you picked is orange
def draw_disk_compare(requests, head, disk_size, way, selected):
    disk_compare_chart.delete("all")
    disk_compare_chart.create_text(210, 15, text="total head movement for each algorithm", fill="black")
    algorithms = [FCFS, SSTF, SCAN, CSCAN, LOOK, CLOOK]

    movements = []
    for a in algorithms:
        scheduler = a(requests, head, disk_size, way)
        movements.append((scheduler.name, scheduler.total_movement()))
    biggest = max(max(m[1] for m in movements), 1)

    for i in range(len(movements)):
        y = 40 + i * 45
        width = movements[i][1] / biggest * 280
        color = "orange" if movements[i][0] == selected else "lightblue"
        disk_compare_chart.create_text(60, y + 12, text=movements[i][0], anchor="e", fill="black")
        disk_compare_chart.create_rectangle(70, y, 70 + width, y + 25, fill=color)
        disk_compare_chart.create_text(78 + width, y + 12, text=movements[i][1], anchor="w", fill="black")


#draws the path the head takes, the numbers across the top are the cylinders and it goes down 1 step at a time
def draw_disk(path, disk_size):
    disk_chart.delete("all")
    scale = 740 / (disk_size - 1)
    step = 270 / len(path)
    disk_chart.create_line(30, 20, 770, 20)
    disk_chart.create_text(30, 10, text="0", fill="black")
    disk_chart.create_text(770, 10, text=disk_size - 1, fill="black")

    for i in range(len(path)):
        x = 30 + path[i] * scale
        y = 35 + i * step
        if i > 0:
            disk_chart.create_line(30 + path[i - 1] * scale, 35 + (i - 1) * step, x, y, fill="blue", width=2)
        disk_chart.create_oval(x - 4, y - 4, x + 4, y + 4, fill="red")
        disk_chart.create_text(x + 18, y, text=path[i], fill="black")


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
memory_tab = tk.Frame(tabs)
disk_tab = tk.Frame(tabs)
tabs.add(memory_tab, text="Memory Allocation")
tabs.add(disk_tab, text="Disk Scheduling")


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

tk.OptionMenu(sched_tab, algorithm, "FCFS", "SJF (Non-preemptive)", "SJF (Preemptive)", "Round Robin", "Priority (Non-preemptive)", "Priority (Preemptive)", "MLFQ").grid(row=3, column=0, columnspan=4)
tk.Label(sched_tab, text="Quantum").grid(row=3, column=4)
quantum_box = tk.Entry(sched_tab, width=5)
quantum_box.insert(0, "2")
quantum_box.grid(row=3, column=5)
tk.Button(sched_tab, text="Run", command=run_clicked).grid(row=3, column=6, columnspan=2)

chart = tk.Canvas(sched_tab, width=800, height=100, bg="white")
chart.grid(row=4, column=0, columnspan=8)

#table of the times for each process
times_table = ttk.Treeview(sched_tab, columns=("process", "arrival", "burst", "completion", "turnaround", "waiting"), show="headings", height=6)
for column in ("process", "arrival", "burst", "completion", "turnaround", "waiting"):
    times_table.heading(column, text=column.capitalize())
    times_table.column(column, width=110, anchor="center")
times_table.grid(row=5, column=0, columnspan=8)

averages_label = tk.Label(sched_tab, text="")
averages_label.grid(row=6, column=0, columnspan=8)

times_chart = tk.Canvas(sched_tab, width=800, height=195, bg="white")
times_chart.grid(row=7, column=0, columnspan=8)

#graph on the right that compares all the algorithms
compare_chart = tk.Canvas(sched_tab, width=420, height=470, bg="white")
compare_chart.grid(row=0, column=8, rowspan=8, padx=10)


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

need_chart = tk.Canvas(bankers_tab, width=340, height=280, bg="white")
need_chart.grid(row=0, column=2, rowspan=5, padx=10)
sequence_chart = tk.Canvas(bankers_tab, width=800, height=110, bg="white")
sequence_chart.grid(row=5, column=0, columnspan=3, pady=10)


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

tk.OptionMenu(page_tab, page_algorithm, "FIFO", "LRU", "OPT").grid(row=0, column=4)
tk.Button(page_tab, text="Run", command=page_clicked).grid(row=0, column=5)

fault_chart = tk.Canvas(page_tab, width=800, height=210, bg="white")
fault_chart.grid(row=1, column=0, columnspan=6)
steps_chart = tk.Canvas(page_tab, width=800, height=230, bg="white")
steps_chart.grid(row=2, column=0, columnspan=6, pady=10)
page_compare_chart = tk.Canvas(page_tab, width=420, height=410, bg="white")
page_compare_chart.grid(row=1, column=6, rowspan=2, padx=10)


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

table_chart = tk.Canvas(philosophers_tab, width=360, height=340, bg="white")
table_chart.grid(row=0, column=4, rowspan=4, padx=10)
waits_chart = tk.Canvas(philosophers_tab, width=800, height=170, bg="white")
waits_chart.grid(row=4, column=0, columnspan=5, pady=10)


#memory allocation tab
#numbers split by commas, the starting numbers are the example from the __main__ in MemoryAllocation.py
tk.Label(memory_tab, text="Partitions").grid(row=0, column=0)
partitions_box = tk.Entry(memory_tab, width=25)
partitions_box.insert(0, "100,500,600,250,200")
partitions_box.grid(row=0, column=1)
tk.Label(memory_tab, text="Process Sizes").grid(row=0, column=2)
memory_box = tk.Entry(memory_tab, width=25)
memory_box.insert(0, "100,220,412,456,188")
memory_box.grid(row=0, column=3)

memory_mode = tk.StringVar(value="First Fit")
tk.OptionMenu(memory_tab, memory_mode, "First Fit", "Best Fit", "Worst Fit").grid(row=0, column=4)
tk.Button(memory_tab, text="Run", command=memory_clicked).grid(row=0, column=5)

memory_chart = tk.Canvas(memory_tab, width=800, height=300, bg="white")
memory_chart.grid(row=1, column=0, columnspan=6)
memory_compare_chart = tk.Canvas(memory_tab, width=420, height=300, bg="white")
memory_compare_chart.grid(row=1, column=6, padx=10)


#disk scheduling tab
#the starting numbers are the example from the __main__ in DiskScheduling.py
tk.Label(disk_tab, text="Requests").grid(row=0, column=0)
requests_box = tk.Entry(disk_tab, width=30)
requests_box.insert(0, "98,183,37,122,14,124,65,67")
requests_box.grid(row=0, column=1)
tk.Label(disk_tab, text="Head").grid(row=0, column=2)
head_box = tk.Entry(disk_tab, width=5)
head_box.insert(0, "53")
head_box.grid(row=0, column=3)
tk.Label(disk_tab, text="Disk Size").grid(row=0, column=4)
disk_size_box = tk.Entry(disk_tab, width=5)
disk_size_box.insert(0, "200")
disk_size_box.grid(row=0, column=5)

direction = tk.StringVar(value="up")
tk.Radiobutton(disk_tab, text="Up", variable=direction, value="up").grid(row=1, column=0)
tk.Radiobutton(disk_tab, text="Down", variable=direction, value="down").grid(row=1, column=1)
disk_algorithm = tk.StringVar(value="FCFS")
tk.OptionMenu(disk_tab, disk_algorithm, "FCFS", "SSTF", "SCAN", "CSCAN", "LOOK", "CLOOK").grid(row=1, column=2, columnspan=2)
tk.Button(disk_tab, text="Run", command=disk_clicked).grid(row=1, column=4, columnspan=2)

disk_result = tk.Label(disk_tab, text="")
disk_result.grid(row=2, column=0, columnspan=6)
disk_chart = tk.Canvas(disk_tab, width=800, height=320, bg="white")
disk_chart.grid(row=3, column=0, columnspan=6)
disk_compare_chart = tk.Canvas(disk_tab, width=420, height=320, bg="white")
disk_compare_chart.grid(row=3, column=6, padx=10)

#run the tabs that already have example numbers so they aren't empty when the window opens
bankers_clicked()
page_clicked()
memory_clicked()
disk_clicked()

window.mainloop()
