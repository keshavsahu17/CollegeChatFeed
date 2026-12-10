"""Order a stream of events by their event time, allowing bounded lateness."""

from dataclasses import dataclass
import heapq


@dataclass(frozen=True)
class Message:
    id: str
    time: int  # Seconds since midnight in a single-day chat session
    text: str
    sender: str

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Message ID must be a non-empty string.")
        if type(self.time) is not int or not 0 <= self.time < 86400:
            raise ValueError("Send time must be within one day.")
        if not isinstance(self.sender, str) or not self.sender.strip():
            raise ValueError("The sender needs a name.")
        if not isinstance(self.text, str) or not self.text.strip():
            raise ValueError("Message text must be a non-empty string.")


class ChatFeed:
    def __init__(self, window=5):
        if type(window) is not int or window < 0:
            raise ValueError("The reorder window must be a non-negative integer.")
        self.window = window
        self.latest_time = None
        self._heap = []
        self._status_by_id = {}
        self.closed = False

    @property
    def cutoff(self):
        if self.latest_time is None:
            return None
        return self.latest_time - self.window

    def status(self, event_id):
        return self._status_by_id.get(event_id, "unknown")

    def next_message(self):
        return self._heap[0][2] if self._heap else None

    def _publish_first(self):
        _, _, event = heapq.heappop(self._heap)
        self._status_by_id[event.id] = "published"
        return event

    def receive(self, event):
        """Return the arrival decision and all events newly ready to publish."""
        if self.closed:
            raise ValueError("The feed is closed.")
        if event.id in self._status_by_id:
            return "duplicate", []
        if self.cutoff is not None and event.time < self.cutoff:
            self._status_by_id[event.id] = "late"
            return "late", []

        # The index grows for every new ID, so equal timestamps keep arrival order.
        index = len(self._status_by_id)
        self._status_by_id[event.id] = "buffered"
        heapq.heappush(self._heap, (event.time, index, event))
        if self.latest_time is None or event.time > self.latest_time:
            self.latest_time = event.time

        published = []
        while self._heap and self._heap[0][0] < self.cutoff:
            published.append(self._publish_first())
        return "accepted", published

    def finish(self):
        """End the stream and release the remaining events in timestamp order."""
        self.closed = True
        return [self._publish_first() for _ in range(len(self._heap))]
