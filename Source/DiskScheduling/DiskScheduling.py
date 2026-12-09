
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
    '''
    SCAN algorithm moves the head in one direction (up or down),
    servicing requests until it reaches the end of the disk,
    then reverses direction and services remaining requests on the way back.
    '''
    name = "SCAN"

    def schedule(self):
        last_cylinder = self.disk_size - 1
        first_cylinder = 0
        direct = self.direction

        if direct == "up":
            # Move up to the end of the disk, then reverse direction
            up_requests = sorted([r for r in self.requests if r >= self.head])
            up_requests2 = sorted([r for r in self.requests if r < self.head], reverse=True)
            if up_requests2: # added a check to see if there are any requests below the head, if so we need to reverse direction
                return up_requests + [last_cylinder] + up_requests2
            return up_requests
        
        if direct == "down":
            # Move down to the start of the disk, then reverse direction
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            down_requests2 = sorted([r for r in self.requests if r > self.head])
            if down_requests2: # added a check to see if there are any requests above the head, if so we need to reverse direction
                return down_requests + [first_cylinder] + down_requests2
            return down_requests


class CSCAN(DiskScheduler):
    '''
    CSCAN algorithm is similar to SCAN, 
    but instead of reversing direction 
    at the end of the disk, it jumps to the 
    other end and continues servicing 
    requests in the same direction.
    '''
    name = "CSCAN"

    def schedule(self):
        last_cylinder = self.disk_size - 1
        first_cylinder = 0
        direct = self.direction

        if direct == "up":
            # Move up to the end of the disk, then jump to the start and continue
            up_requests = sorted([r for r in self.requests if r >= self.head])
            down_requests = sorted([r for r in self.requests if r < self.head])
            if down_requests: # added a check to see if there are any requests below the head, if so we need to jump to the start and continue
                return up_requests + [last_cylinder] +  [first_cylinder] + down_requests
            return up_requests
        
        if direct == "down":
            # Move down to the start of the disk, then jump to the end and continue
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            up_requests = sorted([r for r in self.requests if r > self.head], reverse=True)
            if up_requests: # added a check to see if there are any requests above the head, if so we need to jump to the end and continue
                return down_requests + [first_cylinder] + [last_cylinder] + up_requests
            return down_requests

class LOOK(DiskScheduler):
    '''
    LOOK algorithm is similar to SCAN, but 
    it only goes as far as the last request 
    in each direction, rather than going all 
    the way to the end of the disk.
    '''
    name = "LOOK"

    def schedule(self):
        direct = self.direction

        if direct == "up":
            # Move up to the last request, then reverse direction
            up_requests = sorted([r for r in self.requests if r >= self.head])
            up_requests2 = sorted([r for r in self.requests if r < self.head], reverse=True)
            return up_requests + up_requests2
        
        if direct == "down":
            # Move down to the last request, then reverse direction
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            down_requests2 = sorted([r for r in self.requests if r > self.head])
            return down_requests + down_requests2

class CLOOK(DiskScheduler):
    '''
    CLOOK algorithm is similar to LOOK, but
    instead of reversing direction at the end 
    of the requests, it jumps to the other end 
    and continues servicing requests in the same direction.
    '''
    name = "CLOOK"

    def schedule(self):
        direct = self.direction

        if direct == "up":
            # Move up to the last request, then jump to the first request and continue
            up_requests = sorted([r for r in self.requests if r >= self.head])
            down_requests = sorted([r for r in self.requests if r < self.head])
            return up_requests + down_requests
        
        if direct == "down":
            # Move down to the last request, then jump to the first request and continue
            down_requests = sorted([r for r in self.requests if r <= self.head], reverse=True)
            up_requests = sorted([r for r in self.requests if r > self.head], reverse=True)
            return down_requests + up_requests



if __name__ == "__main__":
    head = 53
    
    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    # requests = [60, 90] # Test for request that are higher than the head
    # requests = [37, 14] # Test for requests that are lower than the head
    
    disk_size = 200
    
    direction = "up"
    # direction = "down" 

    fcfs = FCFS(requests, head, disk_size, direction)
    fcfs.report()

    sstf = SSTF(requests, head, disk_size, direction)
    sstf.report()

    scan = SCAN(requests, head, disk_size, direction)
    scan.report()

    cscan = CSCAN(requests, head, disk_size, direction)
    cscan.report()

    look = LOOK(requests, head, disk_size, direction)
    look.report()

    clook = CLOOK(requests, head, disk_size, direction)
    clook.report()