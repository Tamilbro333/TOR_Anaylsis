import hashlib
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WatermarkDetector:
    """
    Detect traffic watermarking patterns
    Used for tracking traffic across circuit hops
    """
    
    def __init__(self):
        self.watermarks = {}
        
    def extract_watermark(self, packet_data):
        """
        Extract potential watermark from packet
        
        Watermarks can be:
        - Timing patterns
        - Payload signatures
        - Packet size patterns
        """
        # Simple hash-based watermark
        watermark = hashlib.md5(packet_data).hexdigest()[:16]
        return watermark
    
    def detect_watermark_correlation(self, entry_packets, exit_packets):
        """
        Detect if same watermark appears in entry and exit traffic
        """
        entry_watermarks = set()
        exit_watermarks = set()
        
        for packet in entry_packets:
            wm = self.extract_watermark(bytes(packet))
            entry_watermarks.add(wm)
        
        for packet in exit_packets:
            wm = self.extract_watermark(bytes(packet))
            exit_watermarks.add(wm)
        
        # Find common watermarks
        common = entry_watermarks & exit_watermarks
        
        if common:
            logger.info(f"Found {len(common)} common watermarks")
            return {
                'detected': True,
                'common_watermarks': list(common),
                'confidence': len(common) / max(len(entry_watermarks), 1)
            }
        
        return {'detected': False, 'common_watermarks': [], 'confidence': 0.0}


class GuardNodeIdentifier:
    """
    Identify client's guard nodes from long-term usage patterns
    """
    
    def __init__(self):
        self.guard_candidates = {}
        
    def identify_guards(self, client_traffic_history):
        """
        Identify likely guard nodes from historical traffic patterns
        
        Guard nodes are:
        - Used consistently over time (weeks/months)
        - First hop in circuits
        - Limited to 3 guards per client typically
        """
        logger.info("Analyzing traffic for guard node identification")
        
        # Count frequency of relay usage as first hop
        relay_usage = {}
        
        for session in client_traffic_history:
            first_hop = session.get('first_relay')
            if first_hop:
                relay_usage[first_hop] = relay_usage.get(first_hop, 0) + 1
        
        # Guards are used most frequently
        if relay_usage:
            total_sessions = len(client_traffic_history)
            guards = []
            
            for relay, count in sorted(relay_usage.items(), key=lambda x: x[1], reverse=True)[:3]:
                guards.append({
                    'relay_id': relay,
                    'usage_frequency': count / total_sessions,
                    'total_uses': count,
                    'confidence': min(1.0, count / (total_sessions * 0.8))
                })
            
            logger.info(f"Identified {len(guards)} guard node candidates")
            return guards
        
        return []
