# ML Pipeline

This directory contains the machine learning components for TOR traffic classification.

## Components

### 1. LSTM Classifier (`models/lstm_classifier.py`)
- Binary classification: TOR vs Non-TOR traffic
- 2-layer LSTM architecture with 128 units each
- Dropout and batch normalization for regularization
- Target accuracy: 90%+

### 2. Feature Extraction (`feature_extraction/traffic_features.py`)
- Packet-level feature extraction from PCAP files
- Flow-level statistics (CICFlowMeter-style)
- Features include: packet size, timing, TCP flags, protocol info

### 3. Training Script (`train_lstm.py`)
Train the LSTM model on labeled datasets:

```bash
python train_lstm.py --dataset data/cic_tor_dataset.csv --epochs 50
```

### 4. Inference Engine (`inference.py`)
Real-time classification of network traffic:

```bash
python inference.py --pcap sample_traffic.pcap --model models/lstm_tor_classifier
```

## Dataset Requirements

### CIC Tor-nonTor Dataset
- Download from: https://www.unb.ca/cic/datasets/tor.html
- Format: CSV with features and binary labels
- Minimum 10,000 samples for training

### PCAP Files
- TOR traffic on ports 9001, 9030
- Mixed TOR and regular traffic for testing
- Minimum 1000 packets per file

## Model Performance

Target metrics:
- Accuracy: 90%+
- Precision: 88%+
- Recall: 92%+
- False Positive Rate: <5%
- Inference time: <100ms per sequence

## GPU Acceleration

The model uses TensorFlow with CUDA support:
- Recommended: NVIDIA GPU with 4GB+ VRAM
- CUDA 11.8+ and cuDNN 8.6+
- Fallback to CPU if GPU unavailable

## Directory Structure

```
ml-pipeline/
├── models/
│   └── lstm_classifier.py       # LSTM model architecture
├── feature_extraction/
│   └── traffic_features.py      # Feature extractors
├── train_lstm.py                 # Training script
├── inference.py                  # Inference engine
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```
