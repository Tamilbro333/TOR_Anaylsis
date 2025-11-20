import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os
from datetime import datetime


class TorTrafficClassifier:
    """LSTM model for TOR vs Non-TOR traffic classification"""
    
    def __init__(self, sequence_length=20, features_per_packet=10):
        self.sequence_length = sequence_length
        self.features_per_packet = features_per_packet
        self.model = None
        self.scaler = StandardScaler()
        
    def build_model(self):
        """Build LSTM architecture"""
        model = keras.Sequential([
            # Input layer
            layers.Input(shape=(self.sequence_length, self.features_per_packet)),
            
            # First LSTM layer
            layers.LSTM(128, return_sequences=True, dropout=0.3),
            layers.BatchNormalization(),
            
            # Second LSTM layer
            layers.LSTM(128, dropout=0.3),
            layers.BatchNormalization(),
            
            # Dense layers
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.2),
            
            # Output layer (binary classification)
            layers.Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy', 'precision', 'recall', 'AUC']
        )
        
        self.model = model
        return model
    
    def prepare_data(self, X, y, test_size=0.15, val_size=0.15):
        """Prepare and split data for training"""
        # Split data
        X_train, X_temp, y_train, y_temp = train_test_split(
            X, y, test_size=(test_size + val_size), random_state=42
        )
        
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=(test_size / (test_size + val_size)), 
            random_state=42
        )
        
        # Scale features
        n_samples = X_train.shape[0]
        X_train_reshaped = X_train.reshape(-1, self.features_per_packet)
        X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
        X_train = X_train_scaled.reshape(n_samples, self.sequence_length, 
                                         self.features_per_packet)
        
        X_val_reshaped = X_val.reshape(-1, self.features_per_packet)
        X_val_scaled = self.scaler.transform(X_val_reshaped)
        X_val = X_val_scaled.reshape(-1, self.sequence_length, 
                                     self.features_per_packet)
        
        X_test_reshaped = X_test.reshape(-1, self.features_per_packet)
        X_test_scaled = self.scaler.transform(X_test_reshaped)
        X_test = X_test_scaled.reshape(-1, self.sequence_length, 
                                       self.features_per_packet)
        
        return (X_train, y_train), (X_val, y_val), (X_test, y_test)
    
    def train(self, X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
        """Train the model"""
        if self.model is None:
            self.build_model()
        
        # Callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001
        )
        
        model_checkpoint = keras.callbacks.ModelCheckpoint(
            'models/best_model.h5',
            monitor='val_accuracy',
            save_best_only=True
        )
        
        # Train
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stopping, reduce_lr, model_checkpoint],
            verbose=1
        )
        
        return history
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        results = self.model.evaluate(X_test, y_test, verbose=0)
        
        metrics = {
            'loss': results[0],
            'accuracy': results[1],
            'precision': results[2],
            'recall': results[3],
            'auc': results[4]
        }
        
        return metrics
    
    def predict(self, X):
        """Make predictions"""
        # Scale input
        n_samples = X.shape[0]
        X_reshaped = X.reshape(-1, self.features_per_packet)
        X_scaled = self.scaler.transform(X_reshaped)
        X_scaled = X_scaled.reshape(n_samples, self.sequence_length, 
                                    self.features_per_packet)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        return predictions
    
    def save(self, model_path='models/lstm_tor_classifier'):
        """Save model and scaler"""
        os.makedirs(model_path, exist_ok=True)
        
        # Save model
        self.model.save(f'{model_path}/model.h5')
        
        # Save scaler
        joblib.dump(self.scaler, f'{model_path}/scaler.pkl')
        
        # Save metadata
        metadata = {
            'sequence_length': self.sequence_length,
            'features_per_packet': self.features_per_packet,
            'timestamp': datetime.now().isoformat()
        }
        
        import json
        with open(f'{model_path}/metadata.json', 'w') as f:
            json.dump(metadata, f)
        
        print(f"Model saved to {model_path}")
    
    def load(self, model_path='models/lstm_tor_classifier'):
        """Load model and scaler"""
        self.model = keras.models.load_model(f'{model_path}/model.h5')
        self.scaler = joblib.load(f'{model_path}/scaler.pkl')
        
        import json
        with open(f'{model_path}/metadata.json', 'r') as f:
            metadata = json.load(f)
            self.sequence_length = metadata['sequence_length']
            self.features_per_packet = metadata['features_per_packet']
        
        print(f"Model loaded from {model_path}")


if __name__ == "__main__":
    # Example usage
    print("TOR Traffic Classifier - LSTM Model")
    print("=" * 50)
    
    # Initialize classifier
    classifier = TorTrafficClassifier()
    
    # Build model
    model = classifier.build_model()
    print("\nModel Architecture:")
    model.summary()
