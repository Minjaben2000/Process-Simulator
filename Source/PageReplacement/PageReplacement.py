from queue import Queue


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


def OPT(refString: str, numFrames: int, numPages: int):
    """
    Replace the page that will not be used for the longest period of time

    :param refString:
    :param numFrames:
    :param numPages:
    """
    # Need some way to keep track of that
    # Maybe whenever a page needs replacing iterate though string until the next instance of each page?
    # mark 'place' of each page in refString and compare this with current 'place'
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0

    for page, i in zip(refStringInt, range(refStringInt.__len__())):

        if not pageTable.getValidBit(page):

            numFaults += 1
            disk.setItem(page, False)

            if any(frameTable):

                frameidx = frameTable.getNextAvailable()
                frameTable.setFrame(frameidx, False)

                pageTable.setFrame(page, frameidx)
                pageTable.setValidBit(page, True)

            else:

                # Find victim - OPT Version
                activePages = []
                lastUsed = []
                # Search page table
                for j in range(numPages):
                    # Currently assigned to a frame
                    # print(pageTable.getFrame(j), pageTable.getValidBit(j))
                    if pageTable.getValidBit(j):

                        activePages.append(j)
                        cnt = 0
                        for pp in refStringInt[i::1]:
                            if not pp == j:
                                cnt += 1
                            elif pp == j:
                                lastUsed.append(cnt)
                                break


                # Victim is the highest count
                if not lastUsed:
                    victim = activePages[0]
                    break
                victim = activePages[lastUsed.index(max(lastUsed))]

                # Find victim - OPT Version
                disk.setItem(victim, True)

                frame = pageTable.getFrame(victim)
                pageTable.setFrame(victim, -1)
                pageTable.setValidBit(victim, False)

                pageTable.setValidBit(page, True)
                pageTable.setFrame(page, frame)

        else:


            continue

    return numFaults


def LRU(refString: str, numFrames: int, numPages: int):
    """
    Replace the page that has not been used for the longest period of time

    :param refString:
    :param numFrames:
    :param numPages:
    """
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0

    for page, i in zip(refStringInt, range(refStringInt.__len__())):

        if not pageTable.getValidBit(page):

            numFaults += 1
            disk.setItem(page, False)

            if any(frameTable):

                frameidx = frameTable.getNextAvailable()
                frameTable.setFrame(frameidx, False)

                pageTable.setFrame(page, frameidx)
                pageTable.setValidBit(page, True)

            else:

                # Find victim - LRU Version
                activePages = []
                lastUsed = []
                #Search page table
                for j in range(numPages):
                    #Currently assigned to a frame
                    if pageTable.getValidBit(j):

                        activePages.append(j)
                        cnt = 0
                        # search from i backwards to find last use
                        for pp in refStringInt[:(i - refStringInt.__len__()):1]:
                            if not pp == j:
                                cnt += 1
                            elif pp == j:
                                lastUsed.append(cnt)
                                break


                # Victim is the highest count
                victim = activePages[lastUsed.index(max(lastUsed))]


                # Find victim - LRU Version
                disk.setItem(victim, True)

                frame = pageTable.getFrame(victim)
                pageTable.setFrame(victim, -1)
                pageTable.setValidBit(victim, False)

                pageTable.setValidBit(page, True)
                pageTable.setFrame(page, frame)

        else:


            continue

    return numFaults


def FIFO(refString: str, numFrames: int, numPages: int):
    """
    Replace the oldest page

    :param refString:
    :param numFrames:
    :param numPages:
    """
    refStringInt = [int(x) for x in refString.split(',')]
    disk = Disk(numPages)
    pageTable = PageTable(numPages)
    frameTable = FrameTable(numFrames)
    numFaults = 0
    oldQueue = Queue()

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

                # Find victim - FIFO Version
                victim = oldQueue.get()
                # Find victim - FIFO Version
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

def run(refString: str, maxFrames: int, numPages: int):
    #print("steve")
    """
    Page replacement
    1. Find location of desired page (i.e. the next page in refString)
    2. Find a free frame:
        a. If there is a free frame use it
        b. If there is no free frame, use page replacement algorithm to select victim frame
        c. write victim frame to 'disk' (need to decided if we want one or just simulate it.)
    3. Read page into free frame; change the page and frame tables.
    4. Continue
    """

    #run each algorithm starting at one frame upto maxFrames:
    for i in range(1, maxFrames + 1):
        print(f"Faults with {i} frames")
        print(f"FIFO: {FIFO(refString, i, numPages)}")
        print(f"LRU: {LRU(refString, i, numPages)}")
        print(f"OPT: {OPT(refString, i, numPages)}")



if __name__ == "__main__":
    run("1,2,4,6,9,2,8,7,4,9,5,2,4,1,0,2,8,9", 8, 10)
