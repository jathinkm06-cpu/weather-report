"""Linked list (city-wise records) and queue (incoming readings), written from scratch."""

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    """Singly linked list of weather records for ONE city."""
    def __init__(self, city):
        self.city = city
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, record):
        node = Node(record)
        if self.head is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.data
            cur = cur.next

    def __len__(self):
        return self.size

    def to_list(self):
        return list(self)

class Queue:
    """FIFO queue (linked implementation) holding incoming weather readings."""
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, item):
        node = Node(item)
        if self.rear is None:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            raise IndexError("dequeue from empty queue")
        node = self.front
        self.front = node.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return node.data

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size

class CityRecords:
    """Collection of per-city linked lists. Cities are stored in a linked list too,
    so locating a city uses linear search (see algorithms.linear_search)."""
    def __init__(self):
        self.cities = []          # list of LinkedList, one per city

    def add(self, record):
        from algorithms import linear_search
        idx = linear_search(self.cities, record["city"], key=lambda ll: ll.city)
        if idx == -1:
            ll = LinkedList(record["city"])
            self.cities.append(ll)
        else:
            ll = self.cities[idx]
        ll.append(record)
