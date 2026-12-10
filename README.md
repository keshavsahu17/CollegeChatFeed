# College Group Chat Feed

A Python DSA project about putting class messages in the order they were sent.
The input simulates a phone receiving messages out of order and receiving the same message twice.

## Run it on your Mac

1. Unzip the project and open the folder containing **main.py** in VS Code.
2. Choose **Terminal → New Terminal**.
3. Run **python3 main.py**. Python 3.8 or newer is sufficient.

The first part of the output traces arrivals. The final **CLASS CHAT** section shows the conversation a student would read.

### What to look for

| What arrives | What the program does |
| --- | --- |
| M2, Riya’s “Room 204.” at 10:00:12 | Holds the reply in the heap. |
| M1, Keshav’s “Which classroom?” at 10:00:09 | Makes M1 the earliest waiting message. |
| Another copy of M2 | Checks the dictionary, recognizes the ID and skips it. |
| M3 at 10:00:18 | The cutoff advances to 10:00:13. M1 and M2 can now appear in order. |
| M0 at 10:00:05 | Marks M0 as late because its send time falls before the cutoff. |
| End of input | Releases the remaining message, M3. |

### The two data structures

**Min-heap.** Each waiting message has a send time and an arrival index. Python’s heapq keeps the earliest at the root. If two send times match, the smaller arrival index goes first. The program removes messages from the root as the cutoff advances.

**Hash map.** A Python dictionary stores each message ID and its status (buffered, published or late). The program checks the ID first on every arrival. Two students can type identical text and both messages will appear if their IDs are different. A retry with the same ID is skipped even after the original was published.

### Why wait five seconds?

Printing the reply immediately would put “Room 204.” above the question. The program therefore keeps a window of recent send times open. The cutoff is the latest accepted send time minus five seconds. Messages strictly before the cutoff are ready to publish. A new arrival exactly at the cutoff can still join the heap.

This window uses the timestamps on the messages. If input pauses, the pending messages stay buffered until the next timestamp advances the cutoff or the input ends. The sample covers one day and assumes send times use the same clock.

### Try your own messages

Run **python3 main.py live**. Type **add** and answer the four prompts. Enter M2 at 10:00:12 first, then M1 at 10:00:09.

| Command | What you see |
| --- | --- |
| add | Enter a message ID, send time, sender and text. |
| peek | See which message sits at the top of the heap. |
| find M2 | Check the current status of M2 in the hash map. |
| end | Close the input and display the final conversation. |

To watch a retry, enter M2 twice. To experiment with the waiting window, run **python3 main.py live --window 10**.

### Complexity and source files

With **b** messages currently buffered, peeking at the earliest takes O(1). A heap insertion or removal takes O(log(b + 2)). Checking one ID takes O(1) on average. One arrival can release several messages, but each accepted message enters and leaves the heap only once. With **u** distinct IDs and **b** waiting messages, the ordering engine uses O(u + b) memory. The demo also retains the displayed chat for its final summary.

| File | Role |
| --- | --- |
| feed.py | Heap and hash map implementation |
| main.py | Runs the demo, accepts typed input and displays the chat |
| class_chat.jsonl | Sample messages listed in arrival order |
| test_feed.py | Checks ordering, ties, duplicates, cutoff boundaries and invalid times |

Run **python3 -m unittest -v** to check the project. Run **python3 main.py stream < class_chat.jsonl** to read newline-delimited JSON from standard input and print ordered messages as JSON. Duplicate and late notices go to standard error.
