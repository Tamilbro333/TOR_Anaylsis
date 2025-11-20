import numpy as np
from scipy import stats
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimingCorrelator:
    """
    Entry-Exit node correlation using timing attacks
    Implements statistical correlation analysis of packet timestamps
    """
    
    def __init__(self, time_window_ms=100, confidence_threshold=0.8):
        self.time_window_ms = time_window_ms
        self.confidence_threshold = confidence_threshold
        
    def correlate_entry_exit(self, entry_packets, exit_packets):
        """
        Correlate entry and exit node traffic using timing analysis
        
        Args:
            entry_packets: list of (timestamp, size) tuples for entry node
            exit_packets: list of (timestamp, size) tuples for exit node
        
        Returns:
            correlation_results: dict with correlation metrics
        """
        logger.info("Starting entry-exit correlation analysis")
        
        if len(entry_packets) < 10 or len(exit_packets) < 10:
            logger.warning("Insufficient packets for correlation")
            return {
                'correlated': False,
                'confidence': 0.0,
                'matches': []
            }
        
        # Extract timestamps
        entry_times = np.array([p[0] for p in entry_packets])
        exit_times = np.array([p[0] for p in exit_packets])
        
        # Perform cross-correlation
        correlation_score, matches = self._cross_correlate_timestamps(
            entry_times, exit_times
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(correlation_score, matches)
        
        # Statistical significance test
        p_value = self._significance_test(matches, len(entry_packets), len(exit_packets))
        
        results = {
            'correlated': confidence >= self.confidence_threshold and p_value < 0.05,
            'confidence': float(confidence),
            'correlation_coefficient': float(correlation_score),
            'p_value': float(p_value),
            'matches': len(matches),
            'matched_packets': matches,
            'time_window_ms': self.time_window_ms
        }
        
        logger.info(f"Correlation: {results['correlated']}, "
                   f"Confidence: {confidence:.2%}, "
                   f"P-value: {p_value:.4f}")
        
        return results
    
    def _cross_correlate_timestamps(self, entry_times, exit_times):
        """
        Cross-correlate timestamp sequences with time window
        """
        time_window = self.time_window_ms / 1000.0  # Convert to seconds
        matches = []
        
        for i, entry_time in enumerate(entry_times):
            # Find exit packets within time window
            time_diffs = np.abs(exit_times - entry_time)
            within_window = time_diffs <= time_window
            
            if np.any(within_window):
                closest_idx = np.argmin(time_diffs)
                if within_window[closest_idx]:
                    matches.append({
                        'entry_index': i,
                        'exit_index': int(closest_idx),
                        'time_diff_ms': float(time_diffs[closest_idx] * 1000),
                        'entry_timestamp': float(entry_time),
                        'exit_timestamp': float(exit_times[closest_idx])
                    })
        
        # Calculate correlation coefficient
        if len(matches) > 0:
            correlation_score = len(matches) / len(entry_times)
        else:
            correlation_score = 0.0
        
        return correlation_score, matches
    
    def _calculate_confidence(self, correlation_score, matches):
        """
        Calculate confidence score based on correlation and match quality
        """
        if len(matches) == 0:
            return 0.0
        
        # Base confidence from correlation score
        base_confidence = correlation_score
        
        # Adjust based on time consistency
        time_diffs = [m['time_diff_ms'] for m in matches]
        time_consistency = 1.0 - (np.std(time_diffs) / self.time_window_ms)
        time_consistency = max(0.0, time_consistency)
        
        # Combined confidence
        confidence = (base_confidence * 0.7) + (time_consistency * 0.3)
        
        return min(1.0, confidence)
    
    def _significance_test(self, matches, n_entry, n_exit):
        """
        Statistical significance test (chi-square or binomial)
        """
        observed = len(matches)
        expected = (self.time_window_ms / 1000.0) * n_entry * n_exit / max(n_entry, n_exit)
        
        if expected == 0:
            return 1.0
        
        # Simple chi-square test
        chi_square = ((observed - expected) ** 2) / (expected + 1)
        
        # Convert to p-value (simplified)
        p_value = 1.0 / (1.0 + chi_square)
        
        return p_value
    
    def batch_correlate(self, node_traffic_dict):
        """
        Correlate multiple entry-exit node pairs
        
        Args:
            node_traffic_dict: dict of {node_id: [(timestamp, size), ...]}
        
        Returns:
            list of correlation results for high-confidence pairs
        """
        logger.info(f"Batch correlating {len(node_traffic_dict)} nodes")
        
        results = []
        node_ids = list(node_traffic_dict.keys())
        
        # Compare all pairs
        for i in range(len(node_ids)):
            for j in range(i + 1, len(node_ids)):
                entry_node = node_ids[i]
                exit_node = node_ids[j]
                
                correlation = self.correlate_entry_exit(
                    node_traffic_dict[entry_node],
                    node_traffic_dict[exit_node]
                )
                
                if correlation['correlated']:
                    results.append({
                        'entry_node': entry_node,
                        'exit_node': exit_node,
                        **correlation
                    })
        
        # Sort by confidence
        results.sort(key=lambda x: x['confidence'], reverse=True)
        
        logger.info(f"Found {len(results)} high-confidence correlations")
        
        return results


class CircuitReconstructor:
    """Reconstruct 3-hop TOR circuits from correlation data"""
    
    def __init__(self):
        pass
    
    def reconstruct_paths(self, correlations, relay_info):
        """
        Reconstruct likely circuit paths (Guard -> Middle -> Exit)
        
        Args:
            correlations: list of correlation results
            relay_info: dict of relay metadata {relay_id: {type, ip, ...}}
        
        Returns:
            list of reconstructed circuits
        """
        logger.info("Reconstructing circuit paths")
        
        circuits = []
        
        # Group correlations by potential circuits
        # Simplified: match entry with exit through intermediate correlations
        
        for corr in correlations:
            if corr['confidence'] > 0.8:
                circuit = {
                    'guard_node': corr.get('entry_node'),
                    'exit_node': corr.get('exit_node'),
                    'middle_node': None,  # TODO: Infer from network topology
                    'confidence': corr['confidence'],
                    'timestamp': datetime.now().isoformat()
                }
                circuits.append(circuit)
        
        logger.info(f"Reconstructed {len(circuits)} circuits")
        
        return circuits
