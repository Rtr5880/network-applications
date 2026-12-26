#   SMTPMailClient.py
#   Simple SMTP client using raw socket programming
#   Adapted for local testing with a Python SMTP debugging server
#   Sender and recipient are placeholder addresses;
#   no actual emails are sent locally.
#   Virtual environment was simulated using WSL.

# AI Assistance Disclosure: This code was written with the help of AI tools,
# which provided guidance and suggestions for implementing raw SMTP socket
# communication, command sequencing
# and local testing setup. All modifications, debugging, testing, and
# integration were performed personally to ensure correct functionality and
# to reinforce my understanding of SMTP client operations. The AI acted only
# as a reference and support, while the final design, logic, and implementation
# decisions reflect my own work.


from socket import *

# Email message content
msg = "\r\n I love computer networks!"
endmsg = "\r\n.\r\n"

# SERVER CONFIGURATION
# For local testing, use the Python debug server
# To start the debug server, run:
# python -m aiosmtpd -n -l localhost:1025
mailserver = "localhost"  # Local server for testing
server_port = 1025        # Port of the local debug SMTP server

# Create socket called clientSocket and establish a TCP connection with mailserver
clientSocket = socket(AF_INET, SOCK_STREAM)
clientSocket.connect((mailserver, server_port))

# Receive initial server response
recv = clientSocket.recv(1024).decode()
print(recv)
if recv[:3] != '220':
    print('220 reply not received from server.')

# Send HELO command and print server response
heloCommand = 'HELO Alice\r\n'
clientSocket.send(heloCommand.encode())
recv1 = clientSocket.recv(1024).decode()
print(recv1)
if recv1[:3] != '250':
    print('250 reply not received from server.')

# Send MAIL FROM command
mailFrom = "MAIL FROM:<sender@example.com>\r\n"
clientSocket.send(mailFrom.encode())
recv2 = clientSocket.recv(1024).decode()
print("After MAIL FROM: " + recv2)

# Send RCPT TO command
rcptTo = "RCPT TO:<recipient@example.com>\r\n"
clientSocket.send(rcptTo.encode())
recv3 = clientSocket.recv(1024).decode()
print("After RCPT TO: " + recv3)

# Send DATA command
dataCommand = "DATA\r\n"
clientSocket.send(dataCommand.encode())
recv4 = clientSocket.recv(1024).decode()
print("After DATA: " + recv4)

# Send message data (subject + body)
subject = "Subject: Test from SMTP Client\r\n\r\n"
clientSocket.send(subject.encode())
clientSocket.send(msg.encode())

# End message with a single period
clientSocket.send(endmsg.encode())
recv5 = clientSocket.recv(1024).decode()
print("After message body: " + recv5)

# Send QUIT command and print server response
quitCommand = "QUIT\r\n"
clientSocket.send(quitCommand.encode())
recv6 = clientSocket.recv(1024).decode()
print("After QUIT: " + recv6)

# Close the socket
clientSocket.close()
