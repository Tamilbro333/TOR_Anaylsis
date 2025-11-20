import numpy as np
import pandas as pd
from pathlib import Path
import sys
import argparse
import logging

sys.path.append(str(Path(__file__).parent.parent))

from models.lstm_classifier import TorTrafficClassifier
from feature_extraction.traffic_features import TrafficFeatureExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_cic_dataset(dataset_path, sample_size=10000):
    """
    Load CIC Tor-nonTor dataset
    
    Expected format: CSV files with features and label column
    """
    logger.info(f"Loading dataset from: {dataset_path}")
    
    # Load CSV
    df = pd.read_csv(dataset_path)
    
    # Sample if dataset is too large
    if len(df) > sample_size and sample_size > 0:
        df = df.sample(n=sample_size, random_state=42)
        logger.info(f"Sampled {sample_size} rows from dataset")
    
    # Separate features and labels
    # Assuming last column is label: 0=NonTOR, 1=TOR
    X = df.iloc[:, :-1].values
    y = df.iloc[:, -1].values
    
    logger.info(f"Dataset shape: X={X.shape}, y={y.shape}")
    logger.info(f"Class distribution: TOR={np.sum(y)}, NonTOR={len(y)-np.sum(y)}")
    
    return X, y


def create_sequences(X, y, sequence_length=20):
    """Create sequences from flat features"""
    n_samples = len(X) - sequence_length + 1
    features_per_packet = X.shape[1]
    
    X_sequences = []
    y_sequences = []
    
    for i in range(n_samples):
        X_sequences.append(X[i:i+sequence_length])
        y_sequences.append(y[i+sequence_length-1])  # Label of last packet
    
    X_sequences = np.array(X_sequences)
    y_sequences = np.array(y_sequences)
    
    return X_sequences, y_sequences


def train_model(dataset_path, output_path='models/lstm_tor_classifier', 
                sequence_length=20, epochs=50, batch_size=32):
    """Train LSTM model on TOR traffic data"""
    
    # Load dataset
    X, y = load_cic_dataset(dataset_path)
    
    # Create sequences
    logger.info("Creating sequences...")
    X_seq, y_seq = create_sequences(X, y, sequence_length)
    
    logger.info(f"Sequence shape: {X_seq.shape}")
    
    # Initialize classifier
    features_per_packet = X_seq.shape[2]
    classifier = TorTrafficClassifier(
        sequence_length=sequence_length,
        features_per_packet=features_per_packet
    )
    
    # Prepare data
    logger.info("Preparing train/val/test splits...")
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = \
        classifier.prepare_data(X_seq, y_seq)
    
    logger.info(f"Train samples: {len(X_train)}")
    logger.info(f"Val samples: {len(X_val)}")
    logger.info(f"Test samples: {len(X_test)}")
    
    # Train model
    logger.info("Training model...")
    history = classifier.train(
        X_train, y_train,
        X_val, y_val,
        epochs=epochs,
        batch_size=batch_size
    )
    
    # Evaluate
    logger.info("Evaluating model on test set...")
    metrics = classifier.evaluate(X_test, y_test)
    
    logger.info("=" * 50)
    logger.info("Test Set Performance:")
    for metric_name, value in metrics.items():
        logger.info(f"  {metric_name}: {value:.4f}")
    logger.info("=" * 50)
    
    # Save model
    classifier.save(output_path)
    logger.info(f"Model saved to {output_path}")
    
    return classifier, history, metrics


def main():
    parser = argparse.ArgumentParser(description='Train LSTM TOR Traffic Classifier')
    parser.add_argument('--dataset', type=str, required=True, 
                       help='Path to CIC dataset CSV file')
    parser.add_argument('--output', type=str, default='models/lstm_tor_classifier',
                       help='Output directory for trained model')
    parser.add_argument('--sequence-length', type=int, default=20,
                       help='Sequence length for LSTM')
    parser.add_argument('--epochs', type=int, default=50,
                       help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32,
                       help='Training batch size')
    parser.add_argument('--sample-size', type=int, default=10000,
                       help='Number of samples to use (0 for all)')
    
    args = parser.parse_args()
    
    # Train model
    classifier, history, metrics = train_model(
        dataset_path=args.dataset,
        output_path=args.output,
        sequence_length=args.sequence_length,
        epochs=args.epochs,
        batch_size=args.batch_size
    )
    
    logger.info("Training complete!")


if __name__ == "__main__":
    # Example: python train_lstm.py --dataset data/cic_tor_dataset.csv
    main()
