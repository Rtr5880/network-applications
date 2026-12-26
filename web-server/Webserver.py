#   Webserver.py
#   A simple Python TCP web server that listens on a specified port,
#   receives HTTP GET requests from clients, serves the requested files,
#   and returns a 404 error page if the file is not found.

# AI Assistance Disclosure: This code was developed with the help of AI tools,
# which provided guidance on setting up TCP server sockets, handling HTTP requests,
# and implementing proper error handling. All testing, debugging, and structural
# decisions were performed personally to ensure the server behaves correctly,
# serves files properly, and handles 404 errors. The AI acted only as a reference
# to support my understanding and implementation.

# import socket module
from socket import *
import sys  # In order to terminate the program

# Create a TCP server socket
serverSocket = socket(AF_INET, SOCK_STREAM)

# Prepare a server socket
serverPort = 6789
serverSocket.bind(('', serverPort))
serverSocket.listen(1)
print('Server is listening on port', serverPort)

try:
    while True:
        # Establish the connection
        print('Ready to serve...')
        connectionSocket, addr = serverSocket.accept()
        print('Connection from:', addr)

        try:
            # Receive the request message from the client
            message = connectionSocket.recv(1024).decode()
            print('Received message:\n', message)

            # Skip processing if message is empty or not a GET request
            parts = message.split()
            if len(parts) < 2 or parts[0] != "GET" or parts[1] == "/favicon.ico":
                connectionSocket.close()
                continue  # Wait for the next connection

            # Extract the filename from the request
            filename = parts[1]
            f = open(filename[1:])  # Remove leading '/'
            outputdata = f.read()
            f.close()
            print('File Contents:\n', outputdata)

            # Send HTTP 200 OK header
            connectionSocket.send("HTTP/1.1 200 OK\r\n\r\n".encode())

            # Send the content of the requested file to the client
            for i in range(len(outputdata)):
                connectionSocket.send(outputdata[i].encode())
            connectionSocket.send("\r\n".encode())

            connectionSocket.close()
            print('File Sent Successfully')

        except IOError:
            # Send response message for file not found
            error_message = "HTTP/1.1 404 Not Found\r\n\r\n" + \
                            "<html><head></head><body><h1>404 Not Found</h1></body></html>"
            connectionSocket.send(error_message.encode())
            connectionSocket.close()
            print("404 Not Found sent")

except KeyboardInterrupt:
    # Graceful shutdown when Ctrl+C is pressed
    print("\nServer is shutting down.")
    serverSocket.close()
    sys.exit(0)
