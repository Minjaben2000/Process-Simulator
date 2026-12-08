
class DiskScheduler:
    '''
    Base Class for all disk scheduling algorithms. It 
    stores the inputs and does all the shared
    work: total head movement, average seek distance 
    and printing the report.
    '''
    name = "Base"

    def __init__(self, requests, head, disk_size=200, direction="up"):
        self.requests = list(requests)  # a copy, so the caller's list is safe
        self.head = head
        self.disk_size = disk_size      # cylinders are 0 .. disk_size - 1
        self.direction = direction      # "up" (toward higher) or "down"

    def schedule(self): 
        """
        Return the head's path as a list. Each subclass must override this.
        """
        raise NotImplementedError

    def total_movement(self):
        current = self.head
        total = 0
        for cylinder in self.schedule(): # Loops through the requests and calculates the total seek distance
            total += abs(cylinder - current)  # seek distance for this move
            current = cylinder                # the head is now here
        return total

    def average_seek(self):
        return self.total_movement() / len(self.requests) # Average seek distance is total movement divided by number of requests

    def report(self):
        path = self.schedule()
        print(self.name)
        print(f"  Path:           {self.head} -> " + " -> ".join(str(c) for c in path))
        print(f"  Total movement: {self.total_movement()}")
        print(f"  Average seek:   {self.average_seek():.2f}")
        print()


class FCFS(DiskScheduler):
    name = "FCFS"

    def schedule(self):
        # Serve requests in the order they arrived.
        return list(self.requests)

class SSTF(DiskScheduler):
    '''
    Shortest Seek Time First (SSTF) algorithm 
    serves the request that is closest 
    to the current head position.
    Currently doesnt handle ties
    '''
    name = "SSTF"

    def schedule(self):
        current = self.head
        allRequests = list(self.requests)
        order = []

        while allRequests:
            closest = min(allRequests, key=lambda x: abs(x - current))
            order.append(closest) # Add the closest request to the order list
            allRequests.remove(closest) # Remove the closest request from the unsorted list
            current = closest # Update the current head position to the closest request

        return order

class SCAN(DiskScheduler):
    name = "SCAN"

    def schedule(self):
        # TODO: Implement the SCAN algorithm
        raise NotImplementedError("SCAN algorithm is not yet implemented.")

class CSCAN(DiskScheduler):
    name = "CSCAN"

    def schedule(self):
        raise NotImplementedError("CSCAN algorithm is not yet implemented.")

class LOOK(DiskScheduler):
    name = "LOOK"

    def schedule(self):
        raise NotImplementedError("LOOK algorithm is not yet implemented.")

class CLOOK(DiskScheduler):
    name = "CLOOK"

    def schedule(self):

        raise NotImplementedError("CLOOK algorithm is not yet implemented.")



if __name__ == "__main__":
    head = 53
    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    disk_size = 200
    direction = "up"

    fcfs = FCFS(requests, head, disk_size, direction)
    fcfs.report()

    sstf = SSTF(requests, head, disk_size, direction)
    sstf.report()

    scan = SCAN(requests, head, disk_size, direction)
    scan.report()
