# UDPPingerClient.py
# A simple UDP ping client that sends 10 packets to a UDP server
# and measures packet loss and round-trip time (RTT).

# AI Assistance Disclosure: This code was written with the help of AI tools,
# which provided guidance and suggestions for implementing UDP socket
# programming, timeout handling, and network statistics calculations.
# All modifications, debugging, testing, and integration were performed
# personally to ensure correct functionality and to reinforce my understanding
# of how UDP ping clients operate in practice. The AI acted only as a
# reference and support, while the final design, logic, and implementation
# decisions reflect my own work.


from socket import *
import time

# Configuration
serverName = 'localhost'
serverPort = 12000
timeout_seconds = 1
num_pings = 10

# Setup the UDP socket
clientSocket = socket(AF_INET, SOCK_DGRAM)
clientSocket.settimeout(timeout_seconds)

print(f"Pinging {serverName}:{serverPort} with UDP packets...\n")

# Variables to track statistics
rtt_values = []
packets_sent = 0
packets_received = 0

# Send 10 ping messages
for seq in range(1, num_pings + 1):
    message = f"Ping {seq} {time.time()}"
    send_time = time.time()
    packets_sent += 1

    try:
        # Send ping request
        clientSocket.sendto(message.encode(), (serverName, serverPort))

        # Wait for reply (with timeout)
        response, serverAddress = clientSocket.recvfrom(1024)
        recv_time = time.time()

        # Calculate RTT
        rtt = recv_time - send_time
        rtt_values.append(rtt)
        packets_received += 1

        print(f"Reply from {serverAddress}: {response.decode()} | RTT = {rtt:.6f} sec")

    except timeout:
        print(f"Request timed out (Ping {seq})")

# Close socket after test
clientSocket.close()

# Compute and display statistics
print("\nPing Statistics:")
packets_lost = packets_sent - packets_received
loss_rate = (packets_lost / packets_sent) * 100

print(f"Packets: Sent = {packets_sent}, Received = {packets_received}, Lost = {packets_lost} ({loss_rate:.1f}% loss)")

if rtt_values:
    print(f"Round-Trip Times (min/avg/max): "
          f"{min(rtt_values)*1000:.3f} ms / "
          f"{(sum(rtt_values)/len(rtt_values))*1000:.3f} ms / "
          f"{max(rtt_values)*1000:.3f} ms")
else:
    print("No RTT data (all packets lost).")
