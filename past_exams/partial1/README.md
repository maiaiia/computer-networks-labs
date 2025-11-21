Implement a server application that generates a random integer P and communicates to the clients the number of digits of
that number – when the client connects (via TCP).

Implement a client application that receives from a server the number of digits of P. The client generates a random
digit every 5 seconds and sends the digit to the server. The server answers with the positions where the digit is found
on the server’s number.

Spawn multiple clients. The server will announce all clients when it has a winner using UDP. You should design a method
for the server to infer the IP and port where is should communicate with each peer over UDP.
