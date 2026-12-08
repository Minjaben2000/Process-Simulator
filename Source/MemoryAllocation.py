import Process

class MemoryAllocation:
    def __init__(self, Partitions : list[int], Memory : list[Process.Process], mode : int):
        """
        :param Partitions: list of partitioned memory
        :param Memory: list of memory to allocate
        :param mode: memory allocation mode || 1 = First Fit || 2 = Best Fit || 3 = Worst Fit
        """
        self.__Partitions = Partitions
        self.__Memory = Memory
        self.__mode = mode
        self.Allocation = [[] for i in range(len(Partitions))] #Array of where each memory got allocated to

    def Allocate(self):
        tooBig = [] #List of memory blocks that couldn't fit
        for i in range(len(self.__Memory)):
            if(self.__mode == 1):#----------------------------------------------------------First Fit
                j = 0
                while(self.__Memory[i].Memory > self.__Partitions[j]) and j < len(self.__Partitions):
                    j += 1
                if j < len(self.__Partitions):                         #Could Allocate
                    self.Allocation[j].append(self.__Memory[i]) #Add Process to list of alloctions
                    self.__Partitions[j] -= self.__Memory[i].Memory  #Decrease the memory allocated in partition
                else:
                    tooBig.append(self.__Memory[i])
            elif(self.__mode == 2):#---------------------------------------------------------Best Fit
                j = -1  #If j remains -1, then memory couldn't be allocated
                min = self.__Memory[i].Memory
                difference = 0
                for k in range(len(self.__Partitions)):
                    difference = self.__Partitions[k] - self.__Memory[i].Memory
                    if difference >= 0 and difference < min:
                        min = difference
                        j = k
                if not j == -1:
                    self.Allocation[j].append(self.__Memory[i])
                    self.__Partitions[j] -= self.__Memory[i].Memory
                else:
                    tooBig.append(self.__Memory[i])
            else:#---------------------------------------------------------------------------Worst Fit
                j = -1  # If j remains -1, then memory couldn't be allocated
                max = 0
                difference = 0
                for k in range(len(self.__Partitions)):
                    difference = self.__Partitions[k] - self.__Memory[i].Memory
                    print(f"Difference: {difference} Partition: {self.__Partitions[k]} Memory: {self.__Memory[i]}")
                    if difference > max:
                        max = difference
                        j = k
                print(f"Max difference: {max} Partition: {self.__Partitions} on Partition: {self.__Partitions[j]}\n")
                if not j == -1:
                    self.Allocation[j].append(self.__Memory[i])
                    self.__Partitions[j] -= self.__Memory[i].Memory
                else:
                    tooBig.append(self.__Memory[i])
        rList = []
        rList.append(self.Allocation)
        for i in self.Allocation:
            print("Allocated: ", i, "\n")
        rList.append(tooBig)
        print(tooBig)
        return rList

if __name__ == "__main__":
    p1 = Process.Process(1, 4, 1, 3, 100)
    p4 = Process.Process(2, 4, 2, 0, 456)
    p3 = Process.Process(3, 4, 3, 1, 412)
    p2 = Process.Process(4, 10, 1, 3, 220)
    p5 = Process.Process(5, 10, 2, 0, 188)
    pList = [p1, p2, p3, p4, p5]
    partitions = [100, 500, 600, 250, 200]

    memory = MemoryAllocation(partitions, pList, 3)
    memory.Allocate()