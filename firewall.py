import random
import time
import statistics
from datetime import datetime

# XOR ENCRYPTION FUNCTION

def xor_encrypt(text, key="SECRETKEY"):
    encrypted = ""
    for i, char in enumerate(text):
        encrypted += chr(ord(char) ^ ord(key[i % len(key)]))
    return encrypted

#FIREWALL MODULE 

class Firewall:
    def __init__(self):
        self.blocked_ips = {"192.168.1.100", "10.0.0.50", "172.16.0.25"}
        self.blocked_ports = {22, 23, 3389}
        self.allowed_ports = {80, 443, 53}

    def check_packet(self, packet):
        if packet["src_ip"] in self.blocked_ips:
            return False, f"Blocked IP: {packet['src_ip']}"
        if packet["dst_port"] in self.blocked_ports:
            return False, f"Blocked port: {packet['dst_port']}"
        if self.allowed_ports and packet["dst_port"] not in self.allowed_ports:
            return False, f"Port not allowed: {packet['dst_port']}"
        return True, "Allowed"


#SIGNATURE SCANNER MODULE 

class SignatureScanner:
    def __init__(self):
        self.signatures = {
            "SQL Injection": ["' OR '1'='1", "DROP TABLE", "UNION SELECT", "--"],
            "XSS Attack": ["<script>", "javascript:", "onload=", "alert"],
            "Malware": ["MALWARE456", "TROJAN789", "RANSOMWARE", "EXPLOIT"],
            "Command Injection": ["; ls", "| cat", "$(whoami)", "&& rm"]
        }

    def scan_payload(self, payload):
        detected = []
        for attack, patterns in self.signatures.items():
            for p in patterns:
                if p.lower() in payload.lower():
                    detected.append((attack, p))
        return detected
    
#ANOMALY DETECTOR MODULE

class AnomalyDetector:
    def __init__(self, window_size=50, threshold=3.0):
        self.packet_sizes = []
        self.window_size = window_size
        self.threshold = threshold

    def add_packet(self, size):
        self.packet_sizes.append(size)
        if len(self.packet_sizes) > self.window_size:
            self.packet_sizes.pop(0)

    def detect_anomaly(self, current_size):
        if len(self.packet_sizes) < 10:
            return False, 0

        mean = statistics.mean(self.packet_sizes)
        stdev = statistics.stdev(self.packet_sizes) if len(self.packet_sizes) > 1 else 1
        if stdev == 0:
            return False, 0

        z = abs((current_size - mean) / stdev)
        return z > self.threshold, z

#LOGGER MODULE 

class TrafficLogger:
    def __init__(self, log_file="traffic_monitor.log"):
        self.log_file = log_file
        self.start_log()

    def start_log(self):
        with open(self.log_file, "w") as f:
            f.write("="*60 + "\nNETWORK TRAFFIC MONITOR LOG\n")
            f.write(f"Started: {datetime.now()}\n" + "="*60 + "\n\n")

    def log_event(self, event_type, packet, details=""):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S:%f')[:-3]
        entry = f"[{timestamp}] [{event_type}]\n"
        entry += f"  Source: {packet['src_ip']}:{packet['src_port']}\n"
        entry += f"  Destination: {packet['dst_ip']}:{packet['dst_port']}\n"
        entry += f"  Protocol: {packet['protocol']}\n"
        entry += f"  Size: {packet['size']} bytes\n"
        if details:
            entry += f"  Details: {details}\n"
        if packet.get("payload"):
            entry += f"  Payload: {packet['payload'][:100]}...\n"
        entry += "-"*40 + "\n"

        with open(self.log_file, "a") as f:
            f.write(entry)


#TRAFFIC SIMULATOR MODULE

class TrafficSimulator:
    def __init__(self):
        self.normal_ips = [f"192.168.1.{i}" for i in range(1, 51)]
        self.server_ips = [f"10.0.0.{i}" for i in range(1, 21)]
        self.protocols = ["TCP", "UDP", "HTTP", "HTTPS", "DNS"]

    def generate_normal_packet(self):
        return {
            "timestamp": time.time(),
            "src_ip": random.choice(self.normal_ips),
            "src_port": random.randint(1024, 65535),
            "dst_ip": random.choice(self.server_ips),
            "dst_port": random.choice([80, 443, 53, 8080]),
            "protocol": random.choice(self.protocols),
            "size": random.randint(40, 1500),
            "payload": random.choice([
                "GET /index.html HTTP/1.1",
                "Normal user activity",
                "DNS query for google.com",
                "User login with password: ILOVEEDUET",
                "Credit card: 4111-2222-3333-4444",
                "SSN: 123-45-6789 for verification",
                "Secret token: securityxxx"
            ])
        }


# MAIN MONITORING ENGINE

class NetworkTrafficMonitor:
    def __init__(self):
        print("="*60)
        print("NETWORK TRAFFIC MONITOR & FIREWALL SIMULATOR")
        print("="*60)

        self.firewall = Firewall()
        self.scanner = SignatureScanner()
        self.anomaly = AnomalyDetector()
        self.logger = TrafficLogger()

    def monitor_traffic(self, num_packets=20):
        simulator = TrafficSimulator()
        sensitive_keywords = ["password", "credit", "ssn", "card", "secret"]

        for i in range(num_packets):
            packet = simulator.generate_normal_packet()
            print(f"\nPacket {i+1}")

            allowed, reason = self.firewall.check_packet(packet)
            if not allowed:
                print("BLOCKED:", reason)
                self.logger.log_event("FIREWALL_BLOCK", packet, reason)
                continue

            self.anomaly.add_packet(packet["size"])
            anomaly, z = self.anomaly.detect_anomaly(packet["size"])
            if anomaly:
                print(f"ANOMALY DETECTED (Z={z:.2f})")
                self.logger.log_event("ANOMALY", packet, f"Z-Score: {z:.2f}")

            # ================= Sensitive Data Detection (FROM IMAGE) =================
            payload = packet["payload"]
            if any(k in payload.lower() for k in sensitive_keywords):
                print("SENSITIVE DATA FOUND == Encrypting")
                encrypted_payload = xor_encrypt(payload)
                print("Encrypted Payload:", encrypted_payload[:50], "...")
                self.logger.log_event(
                    "SENSITIVE_DATA",
                    packet,
                    f"Encrypted payload: {encrypted_payload[:50]}..."
                )

            attacks = self.scanner.scan_payload(payload)
            for atk, sig in attacks:
                print(f"ATTACK DETECTED: {atk}")
                self.logger.log_event("ATTACK", packet, f"{atk}: {sig}")

            time.sleep(0.1)

# MAIN EXECUTION
if __name__ == "__main__":
    monitor = NetworkTrafficMonitor()
    monitor.monitor_traffic()
