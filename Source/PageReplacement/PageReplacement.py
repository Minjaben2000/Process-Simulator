class Disk():
    """This class is used to represent a disk(potentially, maybe)"""
    __storage = None

    def __init__(self, size: int) -> None:
        self.__storage = dict()
        for i in range(size):
            self.__storage[i] = True #everything starts in disk

    @property
    def get_item(self, int) -> bool:
        return self.__storage[int]



def OPT(refString:str, frames:int):
    """Replace the page that will not be used for the longest period of time"""
    # Need some way to keep track of that
    # Maybe whenever a page needs replacing iterate though string until the next instance of each page?
    # mark 'place' of each page in refString and compare this with current 'place'
    print("steve")



def LRU(refString:str, frames:int):
    """Replace the page that has not been used for the longest period of time"""
    # once again need to have a set of tracking variables
    # increments per iteration?
    print("steve")



def FIFO(refString:str, frames:int):
    """Replace the oldest page"""
    # seems self-explanatory
    print("steve")



def run(refString:str, maxFrames:int):
    print("steve")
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
    for i in range(maxFrames + 1):
        FIFO(refString, i)
        LRU(refString, i)
        OPT(refString, i)
    #   accumulate page faults (need to show both total and faults compared to frame for each algorithm)
    #   Need to display what pages are being replaced at any one time


if __name__ == "__main__":
    run("steve", 5)