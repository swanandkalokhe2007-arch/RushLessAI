import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import joblib
import os
import sys
from datetime import datetime
import threading

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.db import db

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
ENCODER_PATH = os.path.join(os.path.dirname(__file__), "encoder.pkl")
METADATA_PATH = os.path.join(os.path.dirname(__file__), "model_metadata.joblib")

class ModelTrainer:
    """Service for batch training the Random Forest crowd prediction model"""
    
    def __init__(self):
        self.encoder = LabelEncoder()
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.min_records_for_training = 50
        self.training_lock = threading.Lock()

    def load_data_from_db(self):
        """Fetch all historical data from DB and convert to DataFrame"""
        records = db.get_all_records()
        if not records:
            return pd.DataFrame()
            
        df = pd.DataFrame(records)
        
        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            # Ensure hour and day_of_week exist (extracted in db.add_record normally)
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            
        return df

    def preprocess_data(self, df):
        """Feature engineering and encoding"""
        if df.empty or len(df) < self.min_records_for_training:
            return None, None, None
            
        # Sort by timestamp to calculate prev_count
        df = df.sort_values(['location', 'timestamp'])
        
        # Calculate prev_count (previous crowd count for same location)
        df['prev_count'] = df.groupby('location')['people_count'].shift(1).fillna(0)
        
        # Encode location
        df['location_encoded'] = self.encoder.fit_transform(df['location'])
        
        # Features and Target
        features = ['hour', 'day_of_week', 'location_encoded', 'prev_count']
        X = df[features]
        y = df['people_count']
        
        return X, y, df

    def train_model(self, force=False):
        """Batch training pipeline with safety checks"""
        if not self.training_lock.acquire(blocking=False):
            print("⏳ Training already in progress, skipping...")
            return {"status": "busy", "message": "Training already in progress"}
            
        try:
            df = self.load_data_from_db()
            record_count = len(df)
            
            if not force and record_count < self.min_records_for_training:
                print(f"📉 Not enough records for batch training ({record_count}/{self.min_records_for_training})")
                return {
                    "status": "skipped", 
                    "message": f"Need {self.min_records_for_training} records for batch training (currently {record_count})"
                }
                
            print(f"🧠 Batch Training started on {record_count} records...")
            X, y, full_df = self.preprocess_data(df)
            
            if X is None:
                return {"status": "error", "message": "Preprocessing failed"}
                
            # Split data for evaluation
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Train
            self.model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test)
            r2 = r2_score(y_test, y_pred)
            
            # Feature Importance
            importances = dict(zip(['hour', 'day_of_week', 'location', 'prev_count'], 
                                   [float(i) for i in self.model.feature_importances_]))
            
            print(f"✅ Batch Training Complete. R² Score: {r2:.4f}")
            
            metadata = {
                "trained_at": datetime.now().isoformat(),
                "records_count": record_count,
                "r2_score": float(r2),
                "feature_importance": importances
            }
            
            self.save_model(metadata)
            
            return {
                "status": "success",
                "metadata": metadata
            }
            
        except Exception as e:
            print(f"❌ Batch Training failed: {e}")
            return {"status": "error", "message": str(e)}
        finally:
            self.training_lock.release()

    def save_model(self, metadata):
        """Save model, encoder, and metadata to disk"""
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.encoder, ENCODER_PATH)
        joblib.dump(metadata, METADATA_PATH)
        print(f"💾 Model and metadata saved to {os.path.dirname(MODEL_PATH)}")

    def get_status(self):
        """Check if model is trained and get metadata"""
        if os.path.exists(METADATA_PATH):
            try:
                metadata = joblib.load(METADATA_PATH)
                return {
                    "trained": True,
                    "records_count": len(db.get_all_records()),
                    "last_trained": metadata.get("trained_at"),
                    "r2_score": metadata.get("r2_score"),
                    "feature_importance": metadata.get("feature_importance")
                }
            except:
                pass
        
        return {
            "trained": False,
            "records_count": len(db.get_all_records()),
            "message": f"Needs {self.min_records_for_training} records for batch training"
        }

# Global trainer instance
trainer = ModelTrainer()
