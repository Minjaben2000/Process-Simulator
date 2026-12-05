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
        super.__init__()
        self.__Number = Number
        self.__Iterations = Iter
        self.__mutex = mutex
        self.__Processes = Processes
        self.run_event = threading.Event()
        self.pause_event = threading.Event()
        self.process = process

        #init the process threads
        self.process.start()
        self.process.join()
        self.process.pause()

    def Filler(n: int):
        Space = ""

        for i in range(n):
            Space += " "
        Space += "\0"
        return Space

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

    def __ThreadFunc(self):
        Space = ""
        i = 0
        temp = 0
        __timeStamps = [0] * self.__Iterations
        __waitTime = __timeStamps
        __elapsedStamps = __timeStamps

        Space = self.Filler(self.__Number * 2)
        for i in range(self.__Iterations):
            self.Delay()
            temp = time.time()                  #Divide by seconds

            #Safely attempt to acquire lock
            while not self.__mutex[self.__Number].acquire():
                time.sleep(1)
                self.__mutex[self.__Number].release()

            #Safely attempt to acquire lock
            while not self.__mutex[(self.__Number + 1) % self.__Processes].acquire():
                time.sleep(1)
                self.__mutex[(self.__Number + 1) % self.__Processes].release()

            self.__timeStamps[i] = time.time()  # Divide by seconds
            self.__waitTime[i] = (time.time()) - temp  # Divide by seconds
            print("Process ", self.Name(), " began running\n")
            self.process.resume()
            self.Delay()
            self.process.pause()
            print("Process ", self.Name(), " finished running")
            self.__mutex[self.__Number].release()
            self.__elapsedStamps[i] = time.time()  # Divide by seconds
            self.__mutex[(self.__Number + 1) % self.__Processes].release()