from scapy.all import rdpcap, wrpcap, IP, TCP
import numpy as np
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PCAPParser:
    """Parse and analyze PCAP files"""
    
    def __init__(self, pcap_path):
        self.pcap_path = pcap_path
        self.packets = None
        self.flows = {}
        
    def load(self):
        """Load PCAP file"""
        logger.info(f"Loading PCAP: {self.pcap_path}")
        self.packets = rdpcap(self.pcap_path)
        logger.info(f"Loaded {len(self.packets)} packets")
        return self.packets
    
    def filter_tor_traffic(self, ports=[9001, 9030, 443]):
        """Filter packets that match TOR ports"""
        if self.packets is None:
            self.load()
        
        tor_packets = []
        
        for packet in self.packets:
            if packet.haslayer(TCP):
                tcp_layer = packet[TCP]
                if tcp_layer.dport in ports or tcp_layer.sport in ports:
                    tor_packets.append(packet)
        
        logger.info(f"Found {len(tor_packets)} TOR-related packets")
        return tor_packets
    
    def extract_flows(self):
        """Extract network flows from packets"""
        if self.packets is None:
            self.load()
        
        flows = {}
        
        for packet in self.packets:
            if not packet.haslayer(IP):
                continue
            
            ip = packet[IP]
            
            if packet.haslayer(TCP):
                tcp = packet[TCP]
                flow_key = f"{ip.src}:{tcp.sport}-{ip.dst}:{tcp.dport}"
                protocol = "TCP"
            else:
                continue
            
            if flow_key not in flows:
                flows[flow_key] = {
                    'src_ip': ip.src,
                    'dst_ip': ip.dst,
                    'src_port': tcp.sport if 'tcp' in locals() else 0,
                    'dst_port': tcp.dport if 'tcp' in locals() else 0,
                    'protocol': protocol,
                    'packets': [],
                    'timestamps': [],
                    'sizes': [],
                    'start_time': float(packet.time),
                    'end_time': float(packet.time)
                }
            
            flows[flow_key]['packets'].append(packet)
            flows[flow_key]['timestamps'].append(float(packet.time))
            flows[flow_key]['sizes'].append(len(packet))
            flows[flow_key]['end_time'] = float(packet.time)
        
        self.flows = flows
        logger.info(f"Extracted {len(flows)} flows")
        return flows
    
    def get_statistics(self):
        """Get traffic statistics"""
        if self.packets is None:
            self.load()
        
        if not self.flows:
            self.extract_flows()
        
        stats = {
            'total_packets': len(self.packets),
            'total_flows': len(self.flows),
            'total_bytes': sum(len(p) for p in self.packets),
            'unique_src_ips': len(set(p[IP].src for p in self.packets if p.haslayer(IP))),
            'unique_dst_ips': len(set(p[IP].dst for p in self.packets if p.haslayer(IP))),
            'duration': max(float(p.time) for p in self.packets) - min(float(p.time) for p in self.packets) if self.packets else 0,
            'avg_packet_size': np.mean([len(p) for p in self.packets]),
            'protocols': {}
        }
        
        # Protocol distribution
        for packet in self.packets:
            if packet.haslayer(TCP):
                proto = 'TCP'
            elif packet.haslayer('UDP'):
                proto = 'UDP'
            else:
                proto = 'Other'
            
            stats['protocols'][proto] = stats['protocols'].get(proto, 0) + 1
        
        return stats
    
    def export_filtered(self, output_path, packet_list):
        """Export filtered packets to new PCAP"""
        wrpcap(output_path, packet_list)
        logger.info(f"Exported {len(packet_list)} packets to {output_path}")
