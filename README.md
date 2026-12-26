# Network Applications

Network programs and transport protocols written in Python with raw sockets, for EEE3093S at the University of Cape Town, 2025.

| Folder | What it does |
| --- | --- |
| `web-server/` | TCP web server that serves files and returns a 404 when one is missing |
| `udp-pinger/` | UDP ping client and server with simulated packet loss, timeouts and round-trip statistics |
| `smtp-client/` | Mail client that speaks SMTP directly over a TCP socket |
| `reliable-data-transfer/` | Alternating Bit and Go-Back-N protocols |

## Run it

You need Python 3. Only the SMTP test server needs an extra package.

**Web server**

```bash
cd web-server
python3 Webserver.py
```

Open <http://localhost:6789/HelloWorld.html>, or any other filename to see the 404.

**UDP pinger**, in two terminals

```bash
python3 udp-pinger/UDPPingerServer.py
python3 udp-pinger/UDPPingerClient.py
```

```
Reply from ('127.0.0.1', 12000): PING 1 1798268003.469916 | RTT = 0.000252 sec
Request timed out (Ping 2)
...
Packets: Sent = 10, Received = 6, Lost = 4 (40.0% loss)
Round-Trip Times (min/avg/max): 0.038 ms / 0.152 ms / 0.303 ms
```

**SMTP client**, in two terminals. The test server prints the message and sends no real email.

```bash
pip install aiosmtpd
python3 -m aiosmtpd -n -l localhost:1025
python3 smtp-client/SMTPMailClient.py
```

## Reliable data transfer

These files hold the sender (`EntityA`) and receiver (`EntityB`) for each protocol. They plug into the course's network simulator, which is not included, so they do not run on their own.

| | Alternating Bit | Go-Back-N |
| --- | --- | --- |
| Packets in flight | 1 | Up to 8 |
| Acknowledgements | Per packet | Cumulative |
| On timeout | Resend the last packet | Resend the whole window |
| Test conditions | 10% loss, 30% corruption | 20% loss, 20% corruption |
| Messages delivered | 9 of 10 | 10 of 20 |

### Known issues

- **Alternating Bit:** if the very first packet is corrupted, the receiver acknowledges sequence 0 anyway. The two sides then fall out of step and nothing is delivered.
- **Go-Back-N:** messages that arrive while the window is full overwrite each other instead of queueing, so some are never sent.
- **Go-Back-N:** acknowledgement flags are not cleared when sequence numbers wrap around.
