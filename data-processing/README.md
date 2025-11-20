# Data Processing Module

This module handles packet capture analysis, traffic correlation, and forensic analysis.

## Components

### 1. PCAP Parser (`parsers/pcap_parser.py`)
- Load and parse PCAP files
- Filter TOR traffic by port
- Extract network flows
- Generate traffic statistics

### 2. Timing Correlation (`correlation/timing_correlation.py`)
- Entry-Exit node correlation algorithm
- Statistical significance testing
- Circuit path reconstruction
- Batch correlation analysis

### 3. Watermark Detection (`correlation/watermarking.py`)
- Traffic watermark extraction
- Cross-circuit watermark correlation
- Guard node identification from patterns

### 4. TLS Fingerprinting (`forensics/tls_fingerprinting.py`)
- JA3/JA3S hash generation
- TOR browser fingerprint detection
- Certificate analysis

## Usage Examples

### Parse PCAP File
```python
from parsers.pcap_parser import PCAPParser

parser = PCAPParser('traffic.pcap')
parser.load()
tor_packets = parser.filter_tor_traffic()
stats = parser.get_statistics()
```

### Correlate Entry-Exit Nodes
```python
from correlation.timing_correlation import TimingCorrelator

correlator = TimingCorrelator(time_window_ms=100, confidence_threshold=0.8)
result = correlator.correlate_entry_exit(entry_packets, exit_packets)

if result['correlated']:
    print(f"Correlation confidence: {result['confidence']:.2%}")
```

### TLS Fingerprinting
```python
from forensics.tls_fingerprinting import TLSFingerprinter

fingerprinter = TLSFingerprinter()
ja3_hash = fingerprinter.extract_ja3(packet)
is_tor = fingerprinter.is_tor_fingerprint(ja3_hash)
```

## Correlation Algorithm

### Entry-Exit Timing Attack
1. Extract timestamps from entry node traffic
2. Extract timestamps from exit node traffic  
3. Cross-correlate with ±100ms window
4. Calculate correlation coefficient
5. Perform statistical significance test (p-value < 0.05)
6. Compute confidence score (0-100%)

### Circuit Reconstruction
1. Identify high-confidence entry-exit correlations
2. Map to relay network topology
3. Infer middle relay from network graph
4. Reconstruct 3-hop path: Guard → Middle → Exit

## Performance

- PCAP parsing: ~10,000 packets/second
- Correlation analysis: ~1,000 flow pairs/second
- TLS fingerprinting: ~5,000 packets/second
