def OPT(refString:str, frames:int):
    """Replace the page that will not be used for the longest period of time"""
    # Need some way to keep track of that
    # Maybe whenever a page needs replacing iterate though string until the next instance of each page?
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

    #run each algorithm starting at one frame upto maxFrames:
    for i in range(maxFrames + 1):
        FIFO(refString, i)
        LRU(refString, i)
        OPT(refString, i)
    #   accumulate page faults (need to show both total and faults compared to frame for each algorithm)
    #   Need to display what pages are being replaced at any one time


if __name__ == "__main__":
    run("steve", 5)