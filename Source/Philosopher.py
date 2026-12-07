import threading
import time
import Process

class Philosopher(threading.Thread):
    __Number = 0
    __Iterations = 0
    __waitTime = []
    __timeStamps = []
    __elapsedStamps = []
    __task = 0
    __mutex = 0
    __Processes = 0

    def __init__(self, Number: int, Iter: int, mutex, Processes: int, process: Process):
        """
        param - Number: number ID of thread
        param - Iter: number of iterations we want it to run
        param - mutex: mutex lock
        param - Processes: number of total Processes
        param - process: Process object
        """
        temp = [1] * Iter
        super().__init__()
        self.__Number = Number
        self.__Iterations = Iter
        self.__mutex = mutex
        self.__Processes = Processes
        self.run_event = threading.Event()
        self.pause_event = threading.Event()
        self.process = process
        self.__timeStamps = temp
        self.__waitTime = temp
        self.__elapsedStamps = temp


    def Name(self) -> int:
        return self.__Number

    def Delay(self):
        time.sleep(1)

    @property
    def timeStamps(self) -> list[int]:
        return self.__timeStamps
    
    @property
    def waitTimes(self) -> list[int]:
        return self.__waitTime

    @property
    def elapsed(self) -> list[int]:
        return self.__elapsedStamps

    def run(self):
        i = 0
        temp = 0

        for i in range(self.__Iterations):
            self.Delay()
            temp = time.time()                  #Divide by seconds

            #Safely attempt to acquire lock
            while not self.__mutex[self.__Number].acquire(False):
                print(f"p{self.__Number} Couldn't acquire left lock\n")
                time.sleep(1)
            print(f"p{self.__Number} acquired left lock\n")

            #Safely attempt to acquire lock
            while self.__mutex[(self.__Number + 1) % self.__Processes].acquire(False):
                print(f"p{self.__Number} Couldn't acquire right lock\n")
                time.sleep(1)
            print(f"p{self.__Number} acquired right lock\n")

            print(f"len of timestamps {len(self.__timeStamps)}\n iteration: {i}\n Iterations:{self.__Iterations}")
            self.__timeStamps[i] = time.time()  # Divide by seconds
            self.__waitTime[i] = (time.time()) - temp  # Divide by seconds
            print("Process ", self.Name(), " began running\n")
            self.process.pause_event.clear()
            print(f"Pause event cleared\n")
            self.process.run_event.set()
            print(f"Run event set\n")

            self.process.pause_event.wait(1)
            print("Process ", self.Name(), " finished running on iteration: ", i)
            if(self.__mutex[self.__Number].locked()):
                self.__mutex[self.__Number].release()
            self.__elapsedStamps[i] = time.time()  # Divide by seconds
            if(self.__mutex[(self.__Number + 1) % self.__Processes].locked()):
                self.__mutex[(self.__Number + 1) % self.__Processes].release()