import numpy as np
import sys
from pathlib import Path
import argparse
import logging

sys.path.append(str(Path(__file__).parent.parent))

from models.lstm_classifier import TorTrafficClassifier
from feature_extraction.traffic_features import TrafficFeatureExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficInferenceEngine:
    """Real-time traffic classification inference"""
    
    def __init__(self, model_path='models/lstm_tor_classifier'):
        self.classifier = TorTrafficClassifier()
        self.classifier.load(model_path)
        self.feature_extractor = TrafficFeatureExtractor()
        logger.info(f"Model loaded from {model_path}")
    
    def classify_pcap(self, pcap_path, threshold=0.5):
        """
        Classify traffic from PCAP file
        
        Returns:
            results: dict with classification results
        """
        logger.info(f"Analyzing PCAP: {pcap_path}")
        
        # Extract features
        sequences = self.feature_extractor.extract_from_pcap(
            pcap_path,
            sequence_length=self.classifier.sequence_length
        )
        
        if len(sequences) == 0:
            logger.warning("No valid sequences found in PCAP")
            return {
                'total_sequences': 0,
                'tor_sequences': 0,
                'non_tor_sequences': 0,
                'tor_probability': 0.0
            }
        
        logger.info(f"Classifying {len(sequences)} sequences...")
        
        # Predict
        predictions = self.classifier.predict(sequences)
        
        # Calculate statistics
        tor_sequences = np.sum(predictions >= threshold)
        non_tor_sequences = len(predictions) - tor_sequences
        avg_probability = np.mean(predictions)
        
        results = {
            'total_sequences': len(sequences),
            'tor_sequences': int(tor_sequences),
            'non_tor_sequences': int(non_tor_sequences),
            'tor_probability': float(avg_probability),
            'predictions': predictions.flatten().tolist(),
            'classification': 'TOR' if avg_probability >= threshold else 'Non-TOR',
            'confidence': float(max(avg_probability, 1 - avg_probability))
        }
        
        logger.info(f"Classification: {results['classification']}")
        logger.info(f"Confidence: {results['confidence']:.2%}")
        logger.info(f"TOR sequences: {tor_sequences}/{len(sequences)}")
        
        return results
    
    def classify_features(self, feature_sequences, threshold=0.5):
        """
        Classify pre-extracted features
        
        Args:
            feature_sequences: numpy array of shape (n_sequences, sequence_length, n_features)
        
        Returns:
            predictions: array of probabilities
        """
        predictions = self.classifier.predict(feature_sequences)
        return predictions


def main():
    parser = argparse.ArgumentParser(description='TOR Traffic Classification Inference')
    parser.add_argument('--pcap', type=str, required=True,
                       help='Path to PCAP file to analyze')
    parser.add_argument('--model', type=str, default='models/lstm_tor_classifier',
                       help='Path to trained model')
    parser.add_argument('--threshold', type=float, default=0.5,
                       help='Classification threshold (0-1)')
    
    args = parser.parse_args()
    
    # Initialize inference engine
    engine = TrafficInferenceEngine(model_path=args.model)
    
    # Classify traffic
    results = engine.classify_pcap(args.pcap, threshold=args.threshold)
    
    # Display results
    print("\n" + "=" * 50)
    print("CLASSIFICATION RESULTS")
    print("=" * 50)
    print(f"File: {args.pcap}")
    print(f"Classification: {results['classification']}")
    print(f"Confidence: {results['confidence']:.2%}")
    print(f"TOR Probability: {results['tor_probability']:.2%}")
    print(f"TOR Sequences: {results['tor_sequences']}/{results['total_sequences']}")
    print("=" * 50)


if __name__ == "__main__":
    # Example: python inference.py --pcap data/sample.pcap
    main()
