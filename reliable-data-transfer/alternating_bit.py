"""Alternating Bit (stop-and-wait) protocol.

EntityA (sender) and EntityB (receiver) for the EEE3093S reliable data transfer
tasks. These classes plug into the course's network simulator (rdtsim.py),
which provides Pkt, Msg, TRACE, to_layer3, to_layer5, start_timer and
stop_timer. The simulator is course material and is not included here.

AI assistance disclosure: AI tools gave suggestions on protocol design, class structure
and checksum calculations. Modification, debugging, testing and integration were
done personally.
"""

class EntityA:
    def __init__(self, seqnum_limit):
        self.next_seq_num = 0
        self.packet_in_flight = False
        self.last_packet = None

    def output(self, message):
        if self.packet_in_flight:
            if TRACE > 0:
                print("EntityA: Packet in flight, ignoring new message")
            return

        packet = Pkt(seqnum=self.next_seq_num, acknum=0,
                    checksum=0, payload=message.data)
        packet.checksum = self.calculate_checksum(packet)
        self.last_packet = packet
        to_layer3(self, packet)
        start_timer(self, 15.0)
        self.packet_in_flight = True
        if TRACE > 0:
            print(f"EntityA: Sent packet seq={packet.seqnum}")

    def input(self, packet):
        if packet.checksum != self.calculate_checksum(packet):
            if TRACE > 0: print("EntityA: Received corrupted ACK, ignoring")
            return
        if packet.acknum == self.next_seq_num:
            stop_timer(self)
            self.packet_in_flight = False
            self.next_seq_num = 1 - self.next_seq_num
            if TRACE > 0:
                print(f"EntityA: Received ACK for seq={packet.acknum}")
        else:
            if TRACE > 0:
                print(f"EntityA: Received ACK for wrong seq={packet.acknum}")

    def timer_interrupt(self):
        if TRACE > 0:
            print(f"EntityA: Timer expired, resending packet")
        to_layer3(self, self.last_packet)
        start_timer(self, 15.0)

    def calculate_checksum(self, packet):
        checksum = packet.seqnum + packet.acknum
        for byte in packet.payload: checksum += byte
        return checksum


class EntityB:
    def __init__(self, seqnum_limit):
        self.expected_seq_num = 0
        self.last_correct_seq = 1  # Nothing received yet, so never ACK packet 0 early

    def input(self, packet):
        checksum_calc = packet.seqnum + packet.acknum + sum(packet.payload)
        if packet.checksum != checksum_calc:
            ack_num = self.last_correct_seq
            if TRACE > 0:
                print(f"EntityB: Packet corrupted, sending ACK for seq={ack_num}")
        elif packet.seqnum == self.expected_seq_num:
            to_layer5(self, Msg(packet.payload))
            ack_num = packet.seqnum
            self.expected_seq_num = 1 - self.expected_seq_num
            self.last_correct_seq = packet.seqnum
            if TRACE > 0:
                print(f"EntityB: Received correct packet seq={packet.seqnum}")
        else:
            ack_num = self.last_correct_seq
            if TRACE > 0:
                print(f"EntityB: Duplicate packet seq={packet.seqnum}")

        ack_packet = Pkt(seqnum=0, acknum=ack_num, checksum=0, payload=bytes(20))
        ack_packet.checksum = ack_packet.seqnum + ack_packet.acknum + sum(ack_packet.payload)
        to_layer3(self, ack_packet)
        if TRACE > 0: print(f"EntityB: Sent ACK seq={ack_packet.acknum}")

    def timer_interrupt(self): pass
