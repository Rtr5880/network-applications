# Network Applications

Five networking projects written in Python for EEE3093S at the University of Cape Town, 2025. The first three are programs built directly on sockets: a web server, a ping tool and a mail client. The other two are protocols that deliver data reliably over a network that loses and corrupts packets.

| Folder | What it does | Protocol |
| --- | --- | --- |
| `web-server/` | Serves web pages to a browser | HTTP over TCP |
| `udp-pinger/` | Measures round-trip time and packet loss | UDP |
| `smtp-client/` | Sends an email one command at a time | SMTP over TCP |
| `reliable-data-transfer/` | Recovers from lost and corrupted packets | Alternating Bit and Go-Back-N |

## Getting started

You need Python 3. Only the SMTP test server needs an extra package, `aiosmtpd`.

```bash
git clone https://github.com/Rtr5880/network-applications.git
cd network-applications
```

Run the commands below from this folder.

## Web server

Listens on port 6789, reads the filename from each browser request and sends back the file. If the file doesn't exist, it returns a 404 page.

```bash
cd web-server
python3 Webserver.py
```

- <http://localhost:6789/HelloWorld.html> shows the example page.
- <http://localhost:6789/IDontExist.html> shows the 404 page.

Press Ctrl+C to stop it.

**How it works:** the server waits for a connection, checks that the request is a `GET`, opens the file and sends an HTTP header followed by the contents. It handles one connection at a time.

## UDP pinger

The client sends 10 numbered messages and times each reply. The server deliberately ignores about a third of them to imitate an unreliable network.

Start the server, then run the client in a second terminal:

```bash
python3 udp-pinger/UDPPingerServer.py
python3 udp-pinger/UDPPingerClient.py
```

Example output:

```
Reply from ('127.0.0.1', 12000): PING 1 1763926267.4815369 | RTT = 0.001148 sec
Request timed out (Ping 2)
Reply from ('127.0.0.1', 12000): PING 3 1763926268.485108 | RTT = 0.000227 sec
...
Ping Statistics:
Packets: Sent = 10, Received = 8, Lost = 2 (20.0% loss)
Round-Trip Times (min/avg/max): 0.091 ms / 0.296 ms / 1.148 ms
```

**How it works:** UDP doesn't report lost packets, so the client has to notice them itself. If no reply arrives within one second, it counts the packet as lost and moves on.

## SMTP client

Sends an email by speaking SMTP directly over a TCP socket, without Python's built-in mail library.

Start a local test server, then run the client in a second terminal. The test server prints the message and sends no real email.

```bash
pip install aiosmtpd
python3 -m aiosmtpd -n -l localhost:1025
python3 smtp-client/SMTPMailClient.py
```

The client prints the server's reply at each step:

| Client sends | Server replies | Meaning |
| --- | --- | --- |
| (connects) | 220 | Ready |
| `HELO` | 250 | Greeting accepted |
| `MAIL FROM` | 250 | Sender accepted |
| `RCPT TO` | 250 | Recipient accepted |
| `DATA` | 354 | Send the message now |
| Message, ending with a line containing only `.` | 250 | Message accepted |
| `QUIT` | 221 | Closing |

## Reliable data transfer

Real networks lose and corrupt packets. These two protocols detect that and resend until the data arrives correctly and in order.

Both use the same building blocks:

- **Checksums** to detect corrupted packets
- **Sequence numbers** to spot duplicates and missing packets
- **Acknowledgements** so the sender knows what arrived
- **Timers** to resend when no acknowledgement comes back

| | Alternating Bit | Go-Back-N |
| --- | --- | --- |
| File | `alternating_bit.py` | `go_back_n.py` |
| Packets in flight | 1 | Up to 8 |
| Acknowledgements | One per packet | One can cover several packets |
| On timeout | Resends the last packet | Resends every unacknowledged packet |
| Message arrives when it can't be sent yet | Dropped | Queued until there is space |
| Main strength | Simple | Faster, because it doesn't wait after every packet |

This is how Go-Back-N recovers from a lost packet:

```mermaid
sequenceDiagram
    participant A as Sender
    participant B as Receiver
    A->>B: Packet 0
    B->>A: ACK 0
    A-xB: Packet 1 (lost)
    A->>B: Packet 2
    B->>A: ACK 0 (still waiting for 1)
    Note over A: Timer expires
    A->>B: Packet 1
    A->>B: Packet 2
    B->>A: ACK 1
    B->>A: ACK 2
```

Each file contains the sender (`EntityA`) and receiver (`EntityB`). They plug into the course's network simulator, which isn't included, so they don't run on their own.

## Limitations

- The web server is for local use only. It doesn't restrict which files can be requested, so it should not be exposed to the internet.
- The SMTP client has no encryption or login, so it won't work with providers such as Gmail.

## Author

Mokhele Malepe
