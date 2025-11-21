NxN matrix
Server selects a random position where Waldo is hiding

Clients connect to server via UDP
During each round, they send a guess to the server via UDP. The server sends the Manhattan distance back.
After a round ends, the server sends the best guess back to every client via tcp


Clientul face 2 conexiuni cu sv (una TCP, una UDP)