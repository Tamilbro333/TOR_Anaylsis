import numpy as np
import pandas as pd
from scapy.all import rdpcap, IP, TCP, UDP
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficFeatureExtractor:
    """Extract features from network traffic for ML models"""
    
    def __init__(self):
        self.features = []
        
    def extract_from_pcap(self, pcap_path, sequence_length=20):
        """
        Extract features from PCAP file
        
        Features extracted per packet:
        1. Packet size
        2. Inter-arrival time
        3. Direction (incoming/outgoing)
        4. TCP flags
        5. Packet sequence in flow
        6. Payload size
        7. Header size
        8. Protocol (TCP=1, UDP=2, Other=0)
        9. Port number (normalized)
        10. Flow duration
        """
        logger.info(f"Reading PCAP file: {pcap_path}")
        packets = rdpcap(pcap_path)
        
        features = []
        flows = {}
        
        prev_time = None
        
        for i, packet in enumerate(packets):
            if not packet.haslayer(IP):
                continue
            
            # Extract basic features
            ip_layer = packet[IP]
            packet_size = len(packet)
            
            # Inter-arrival time
            if prev_time is None:
                inter_arrival = 0
            else:
                inter_arrival = float(packet.time - prev_time)
            prev_time = packet.time
            
            # Protocol
            if packet.haslayer(TCP):
                protocol = 1
                transport_layer = packet[TCP]
                port = transport_layer.dport
                
                # TCP flags
                tcp_flags = int(transport_layer.flags)
            elif packet.haslayer(UDP):
                protocol = 2
                transport_layer = packet[UDP]
                port = transport_layer.dport
                tcp_flags = 0
            else:
                protocol = 0
                port = 0
                tcp_flags = 0
            
            # Flow identification
            flow_key = f"{ip_layer.src}_{ip_layer.dst}_{port}"
            if flow_key not in flows:
                flows[flow_key] = {
                    'start_time': float(packet.time),
                    'packet_count': 0,
                    'total_bytes': 0
                }
            
            flows[flow_key]['packet_count'] += 1
            flows[flow_key]['total_bytes'] += packet_size
            
            # Calculate flow duration
            flow_duration = float(packet.time) - flows[flow_key]['start_time']
            
            # Direction (simple heuristic: 0=outgoing, 1=incoming)
            direction = 1 if str(port) in ['9001', '9030', '443'] else 0
            
            # Payload size
            payload_size = len(packet) - (len(packet[IP]) if packet.haslayer(IP) else 0)
            header_size = len(packet) - payload_size
            
            # Normalized port
            port_normalized = port / 65535.0
            
            # Create feature vector
            feature_vector = [
                packet_size,
                inter_arrival,
                direction,
                tcp_flags,
                flows[flow_key]['packet_count'],
                payload_size,
                header_size,
                protocol,
                port_normalized,
                flow_duration
            ]
            
            features.append(feature_vector)
        
        logger.info(f"Extracted {len(features)} packet features")
        
        # Create sequences
        sequences = self._create_sequences(features, sequence_length)
        
        return sequences
    
    def _create_sequences(self, features, sequence_length):
        """Create sequences of packets for LSTM"""
        sequences = []
        
        for i in range(len(features) - sequence_length + 1):
            sequence = features[i:i + sequence_length]
            sequences.append(sequence)
        
        return np.array(sequences)
    
    def extract_from_csv(self, csv_path, label_column='label'):
        """Extract features from CIC dataset CSV format"""
        logger.info(f"Reading CSV file: {csv_path}")
        df = pd.read_csv(csv_path)
        
        # Extract labels if present
        if label_column in df.columns:
            labels = df[label_column].values
            df = df.drop(columns=[label_column])
        else:
            labels = None
        
        # Convert to numpy array
        features = df.values
        
        logger.info(f"Extracted {len(features)} samples from CSV")
        
        return features, labels
    
    def extract_flow_statistics(self, pcap_path):
        """
        Extract flow-level statistics (for CICFlowMeter-style features)
        """
        packets = rdpcap(pcap_path)
        flows = {}
        
        for packet in packets:
            if not packet.haslayer(IP):
                continue
            
            ip_layer = packet[IP]
            
            if packet.haslayer(TCP):
                transport = packet[TCP]
                protocol = 'TCP'
            elif packet.haslayer(UDP):
                transport = packet[UDP]
                protocol = 'UDP'
            else:
                continue
            
            # Flow key
            flow_key = f"{ip_layer.src}:{transport.sport}-{ip_layer.dst}:{transport.dport}"
            
            if flow_key not in flows:
                flows[flow_key] = {
                    'protocol': protocol,
                    'packets': [],
                    'bytes': [],
                    'timestamps': [],
                    'flags': []
                }
            
            flows[flow_key]['packets'].append(packet)
            flows[flow_key]['bytes'].append(len(packet))
            flows[flow_key]['timestamps'].append(float(packet.time))
            
            if protocol == 'TCP':
                flows[flow_key]['flags'].append(int(transport.flags))
        
        # Calculate statistics for each flow
        flow_stats = []
        
        for flow_key, flow_data in flows.items():
            if len(flow_data['packets']) < 2:
                continue
            
            timestamps = np.array(flow_data['timestamps'])
            bytes_array = np.array(flow_data['bytes'])
            
            stats = {
                'flow_duration': timestamps[-1] - timestamps[0],
                'total_fwd_packets': len(flow_data['packets']),
                'total_bwd_packets': 0,  # Simplified
                'total_length_fwd_packets': np.sum(bytes_array),
                'fwd_packet_length_max': np.max(bytes_array),
                'fwd_packet_length_min': np.min(bytes_array),
                'fwd_packet_length_mean': np.mean(bytes_array),
                'fwd_packet_length_std': np.std(bytes_array),
                'flow_bytes_per_sec': np.sum(bytes_array) / (timestamps[-1] - timestamps[0] + 0.001),
                'flow_packets_per_sec': len(flow_data['packets']) / (timestamps[-1] - timestamps[0] + 0.001),
                'protocol': flow_data['protocol']
            }
            
            flow_stats.append(stats)
        
        return pd.DataFrame(flow_stats)


if __name__ == "__main__":
    # Example usage
    extractor = TrafficFeatureExtractor()
    print("Traffic Feature Extractor initialized")
