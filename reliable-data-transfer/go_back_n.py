"""Go-Back-N protocol with a window of 8.

EntityA (sender) and EntityB (receiver) for the EEE3093S reliable data transfer
tasks. These classes plug into the course's network simulator (rdtsim_5.py),
which provides Pkt, Msg, TRACE, to_layer3, to_layer5, start_timer and
stop_timer. The simulator is course material and is not included here.

AI assistance disclosure: AI tools gave protocol design guidance, debugging support and
help with documentation structure. Final design decisions, implementation,
testing and verification were done personally.
"""

class EntityA:
    # The following method will be called once (only) before any other
    # EntityA methods are called. You can use it to do any initialization.
    #
    # seqnum_limit is "the number of distinct seqnum values that your protocol
    # may use." The seqnums and acknums in all layer3 Pkts must be between
    # zero and seqnum_limit-1, inclusive. E.g., if seqnum_limit is 16, then
    # all seqnums must be in the range 0-15.
    def __init__(self, seqnum_limit):
        self.window_size = 8
        self.seqnum_limit = seqnum_limit
        self.base = 0                    # Oldest unacknowledged packet
        self.next_seq_num = 0            # Next sequence number to use
        self.buffer = [None] * 50        # Buffer for up to 50 messages
        self.packets = [None] * 50       # Buffer for packet copies
        self.timer_running = False
        self.ack_received = [False] * 50 # Track ACK status

        if TRACE > 0:
            print(f"EntityA: GBN initialized with window_size={self.window_size}, seqnum_limit={seqnum_limit}")

    # Called from layer 5, passed the data to be sent to other side.
    # The argument `message` is a Msg containing the data to be sent.
    def output(self, message):
        # Always store the message in buffer first
        self.buffer[self.next_seq_num] = message

        if not self.window_is_open():
            if TRACE > 0:
                print(f"EntityA: Window full, buffering packet seq={self.next_seq_num}")
            return

        # Window has space - create and send packet
        packet = self.make_packet(self.next_seq_num, message)
        self.packets[self.next_seq_num] = packet
        to_layer3(self, packet)

        if not self.timer_running:
            start_timer(self, 15.0)
            self.timer_running = True

        if TRACE > 0:
            print(f"EntityA: Sent packet seq={self.next_seq_num}, base={self.base}")

        self.next_seq_num = (self.next_seq_num + 1) % self.seqnum_limit
    # Called from layer 3, when a packet arrives for layer 4 at EntityA.
    # The argument `packet` is a Pkt containing the newly arrived packet.
    def input(self, packet):
        # Verify checksum
        if packet.checksum != self.calculate_checksum(packet):
            if TRACE > 0:
                print("EntityA: Received corrupted ACK, ignoring")
            return

        ack_num = packet.acknum

        # Check if ACK is within expected range
        if self.is_between(self.base, ack_num, self.next_seq_num):
            if TRACE > 0:
                print(f"EntityA: Received ACK for seq={ack_num}, base was={self.base}")

            # Mark all packets up to ack_num as acknowledged
            seq = self.base
            while seq != (ack_num + 1) % self.seqnum_limit:
                self.ack_received[seq] = True
                seq = (seq + 1) % self.seqnum_limit

            # Move base to first unacknowledged packet
            old_base = self.base
            while self.ack_received[self.base] and self.base != self.next_seq_num:
                self.base = (self.base + 1) % self.seqnum_limit

            # Send any buffered packets that now fall within the window
            self.send_buffered_packets()

            # Handle timer
            if self.base == self.next_seq_num:
                # All packets acknowledged
                stop_timer(self)
                self.timer_running = False
                if TRACE > 0:
                    print(f"EntityA: All packets ACKed, stopped timer")
            else:
                # Restart timer for new base
                stop_timer(self)
                start_timer(self, 15.0)
                if TRACE > 0:
                    print(f"EntityA: Restarted timer for new base={self.base}")

            if TRACE > 0:
                print(f"EntityA: New base={self.base}, next_seq={self.next_seq_num}")

        else:
            if TRACE > 0:
                print(f"EntityA: Received out-of-window ACK {ack_num}, base={self.base}")

    # Called when A's timer goes off.
    def timer_interrupt(self):
        if TRACE > 0:
            print(f"EntityA: Timer expired, resending window from base={self.base}")

        # Resend all packets in current window
        seq = self.base
        count = 0
        while count < self.window_size and seq != self.next_seq_num:
            if self.packets[seq] is not None:
                to_layer3(self, self.packets[seq])
                count += 1
                if TRACE > 0:
                    print(f"EntityA: Resent packet seq={seq}")
            seq = (seq + 1) % self.seqnum_limit

        # Restart timer
        start_timer(self, 15.0)
        if TRACE > 0:
            print(f"EntityA: Restarted timer after resending {count} packets")

    def send_buffered_packets(self):
        """Send any buffered packets that now fall within the window"""
        seq = self.base
        sent_count = 0

        while self.in_window(seq) and seq != self.next_seq_num:
            if self.packets[seq] is not None and not self.ack_received[seq]:
                # Packet exists but not sent yet (was outside window)
                to_layer3(self, self.packets[seq])
                sent_count += 1
                if TRACE > 0:
                    print(f"EntityA: Sent buffered packet seq={seq}")
            seq = (seq + 1) % self.seqnum_limit

        if sent_count > 0 and TRACE > 0:
            print(f"EntityA: Sent {sent_count} buffered packets")

    def make_packet(self, seqnum, message):
        packet = Pkt(
            seqnum=seqnum,
            acknum=0,
            checksum=0,
            payload=message.data
        )
        packet.checksum = self.calculate_checksum(packet)
        return packet

    def in_window(self, seqnum):
        """Check if sequence number is within current window"""
        if self.base <= self.next_seq_num:
            return self.base <= seqnum < self.next_seq_num
        else:
            # Handle wrap-around
            return seqnum >= self.base or seqnum < self.next_seq_num

    def window_is_open(self):
        """Return True if there is space in the window to send a new packet."""
        window_used = (self.next_seq_num - self.base + self.seqnum_limit) % self.seqnum_limit
        return window_used < self.window_size

    def get_window(self):
        """Get list of sequence numbers in current window"""
        window = []
        seq = self.base
        for _ in range(self.window_size):
            if seq == self.next_seq_num:
                break
            window.append(seq)
            seq = (seq + 1) % self.seqnum_limit
        return window

    def is_between(self, start, middle, end):
        """Check if middle is between start and end (considering wrap-around)"""
        if start <= end:
            return start <= middle < end
        else:
            return middle >= start or middle < end

    def calculate_checksum(self, packet):
        checksum = packet.seqnum + packet.acknum
        for byte in packet.payload:
            checksum += byte
        return checksum


class EntityB:
    # The following method will be called once (only) before any other
    # EntityB methods are called. You can use it to do any initialization.
    #
    # See comment above `EntityA.__init__` for the meaning of seqnum_limit.
    def __init__(self, seqnum_limit):
        self.expected_seq_num = 0
        self.seqnum_limit = seqnum_limit # Store the sequence number limit

    # Called from layer 3, when a packet arrives for layer 4 at EntityB.
    # The argument `packet` is a Pkt containing the newly arrived packet.
    def input(self, packet):
        # Always send cumulative ACK for last in-order packet received
        ack_num = (self.expected_seq_num - 1) % self.seqnum_limit

        # Verify checksum first
        checksum_calc = packet.seqnum + packet.acknum + sum(packet.payload)
        if packet.checksum == checksum_calc and packet.seqnum == self.expected_seq_num:
            # Valid in-order packet
            to_layer5(self, Msg(packet.payload))
            self.expected_seq_num = (self.expected_seq_num + 1) % self.seqnum_limit
            ack_num = packet.seqnum # Update ACK to this sequence number
            if TRACE > 0:
                print(f"EntityB: Received correct packet seq={packet.seqnum}, delivered to layer5")
        else:
            if TRACE > 0:
                print(f"EntityB: Packet seq={packet.seqnum} not in-order or corrupted, sending ACK for seq={ack_num}")

        # Send ACK (always cumulative)
        ack_payload = bytes(20)
        ack_packet = Pkt(seqnum=0, acknum=ack_num, checksum=0, payload=ack_payload)
        ack_packet.checksum = ack_packet.seqnum + ack_packet.acknum + sum(ack_payload)
        to_layer3(self, ack_packet)

        if TRACE > 0:
            print(f"EntityB: Sent ACK seq={ack_packet.acknum}")

    # Called when B's timer goes off.
    def timer_interrupt(self):
        pass
