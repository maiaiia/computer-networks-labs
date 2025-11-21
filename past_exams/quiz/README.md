# Distributed quiz

Implement a distributed quiz to asses your students' ability to perform simple arithmetical expressions, using both TCP and UDP for communication.

**Don't focus on actually implementing the logic of solving the arithmetical expression on the client side. You can get a maximum grade even if you send random values as teh student's answer**

## Server (teacher)
Sends a list of simple arithmetical expressions as a string, every 2 seconds, to all clients (original problem statement used broadcast on 7777). The arithmetical expressions are separated by a semicolon.

For example, the server might send the string "10+2;4/3;3+1"

The server will also handle TCP connections from each student to get the answers from the quiz. After a student sends the N answers (where N is the number of questions), the server computes the score and sends it to the student via TCP.

The quiz will end afetr 12 seconds. After this amount of time has passed, the server stops broadcasting the test and waits for all answers from the students that are already connected to the test

## Clients (students)

The students listen on UDP port 7777 to get the test from the server

Upon receiving the test, the students connect to the server using a TCP connection on port 1234, and then send their answers to the server (teacher). First, the student sends the question index and then the answer for the question (pay attention, these are numerical data!). For example, to send the answer for the first question, the student first sends the value 0 (the index of the question) and then 12 (the answer for that question)

A student can send at most N answers (where N is the number of questions)