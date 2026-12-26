# UDPPingerServer.py
# A simple UDP ping server that simulates packet loss

# AI Assistance Disclosure: This code was written with the help of AI tools,
# which provided guidance and suggestions for implementing UDP socket
# programming, timeout handling, and network statistics calculations.
# All modifications, debugging, testing, and integration were performed
# personally to ensure correct functionality and to reinforce my understanding
# of how UDP ping clients operate in practice. The AI acted only as a
# reference and support, while the final design, logic, and implementation
# decisions reflect my own work.

import random
import sys
from socket import *

# Create a UDP socket
# Notice the use of SOCK_DGRAM for UDP packets
serverSocket = socket(AF_INET, SOCK_DGRAM)

# Assign IP address and port number to socket
serverSocket.bind(('', 12000))

print("UDP Pinger Server is ready to receive on port 12000...")

try:
    while True:
        # Generate random number in the range of 0 to 10
        rand = random.randint(0, 10)

        # Receive the client packet along with the address it is coming from
        message, address = serverSocket.recvfrom(1024)

        # Capitalize the message from the client
        message = message.upper()

        # Simulate packet loss
        if rand < 4:
            print("Packet lost (simulated).")
            continue

        # Otherwise, the server responds
        serverSocket.sendto(message, address)
        print(f"Replied to {address} with message: {message.decode()}")

except KeyboardInterrupt:
    # Graceful shutdown when Ctrl+C is pressed
    print("\nServer is shutting down.")
    serverSocket.close()
    sys.exit(0)
