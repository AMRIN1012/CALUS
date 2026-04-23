"""
ML Training Pipeline for Fraud Detection
Kaggle Credit Card Fraud Dataset Training
XGBoost + Isolation Forest + Autoencoder
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             f1_score, roc_auc_score, confusion_matrix, 
                             classification_report, roc_curve, auc)
from sklearn.ensemble import IsolationForest
import xgboost as xgb
from imblearn.over_sampling import SMOTE
import tensorflow as tf
from tensorflow.keras import layers
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')


class FraudDetectionMLPipeline:
    """
    Complete ML Pipeline for Fraud Detection
    Handles training, evaluation, and model persistence
    """
    
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.xgboost_model = None
        self.isolation_forest_model = None
        self.autoencoder_model = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_names = None
        self.metrics = {}
        
    # ==================== DATA LOADING & PREPROCESSING ====================
    
    def load_kaggle_dataset(self, filepath=None):
        """
        Load Kaggle Credit Card Fraud Dataset
        Download from: https://www.kaggle.com/mlg-ulb/creditcardfraud
        """
        if filepath is None:
            filepath = "data/creditcard.csv"
        
        print(f"📥 Loading dataset from {filepath}...")
        df = pd.read_csv(filepath)
        
        print(f"✅ Dataset loaded: {df.shape[0]} transactions, {df.shape[1]} features")
        print(f"   Fraud cases: {df['Class'].sum()} ({df['Class'].mean()*100:.2f}%)")
        
        return df
    
    def preprocess_data(self, df, is_training=True):
        """
        Preprocess raw data for ML models
        - Handle missing values
        - Feature scaling
        - Categorical encoding
        """
        print("\n🔧 Preprocessing data...")
        
        df = df.copy()
        
        # Handle missing values
        df = df.dropna()
        
        # Separate features and target
        if 'Class' in df.columns:
            X = df.drop(['Class', 'Time'], axis=1)
            y = df['Class']
        else:
            X = df
            y = None
        
        # Initialize or apply scaler
        if is_training:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        self.feature_names = X.columns.tolist()
        
        print(f"✅ Preprocessing complete: {X_scaled.shape[0]} samples, {X_scaled.shape[1]} features")
        
        if y is not None:
            return X_scaled, y.values
        return X_scaled, None
    
    def handle_class_imbalance(self, X_train, y_train):
        """
        Handle class imbalance using SMOTE
        Oversample minority class (fraud)
        """
        print(f"\n⚖️  Handling class imbalance with SMOTE...")
        print(f"   Before SMOTE - Fraud: {(y_train == 1).sum()}, Legit: {(y_train == 0).sum()}")
        
        smote = SMOTE(random_state=self.random_state, sampling_strategy=0.5)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        
        print(f"   After SMOTE - Fraud: {(y_train_balanced == 1).sum()}, Legit: {(y_train_balanced == 0).sum()}")
        
        return X_train_balanced, y_train_balanced
    
    # ==================== MODEL TRAINING ====================
    
    def train_xgboost_model(self, X_train, y_train, X_val=None, y_val=None):
        """
        Train XGBoost classifier for fraud detection
        """
        print("\n🚀 Training XGBoost Model...")
        
        # Balance dataset
        X_train_balanced, y_train_balanced = self.handle_class_imbalance(X_train, y_train)
        
        # Create evaluation set
        eval_set = None
        if X_val is not None and y_val is not None:
            eval_set = [(X_val, y_val)]
        
        # Train XGBoost
        self.xgboost_model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=7,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=1,
            reg_alpha=0.5,
            random_state=self.random_state,
            scale_pos_weight=(y_train_balanced == 0).sum() / (y_train_balanced == 1).sum(),
            eval_metric='logloss',
            use_label_encoder=False,
            verbosity=1
        )
        
        self.xgboost_model.fit(
            X_train_balanced, y_train_balanced,
            eval_set=eval_set,
            early_stopping_rounds=20 if eval_set else None,
            verbose=False
        )
        
        print("✅ XGBoost model training complete!")
        
        return self.xgboost_model
    
    def train_isolation_forest(self, X_train):
        """
        Train Isolation Forest for anomaly detection
        """
        print("\n🌲 Training Isolation Forest...")
        
        self.isolation_forest_model = IsolationForest(
            contamination=0.05,
            random_state=self.random_state,
            n_jobs=-1
        )
        
        self.isolation_forest_model.fit(X_train)
        
        print("✅ Isolation Forest training complete!")
        
        return self.isolation_forest_model
    
    def train_autoencoder(self, X_train_val, X_test=None, epochs=50):
        """
        Train Autoencoder for anomaly detection
        Reconstructs normal transactions; detects anomalies via reconstruction error
        """
        print("\n🧠 Training Autoencoder...")
        
        input_dim = X_train_val.shape[1]
        
        # Autoencoder architecture
        encoder = layers.Input(shape=(input_dim,))
        encoded = layers.Dense(20, activation='relu')(encoder)
        encoded = layers.Dense(10, activation='relu')(encoded)
        
        decoded = layers.Dense(20, activation='relu')(encoded)
        decoded = layers.Dense(input_dim, activation='sigmoid')(decoded)
        
        self.autoencoder_model = tf.keras.Model(encoder, decoded)
        
        self.autoencoder_model.compile(
            optimizer='adam',
            loss='mse'
        )
        
        # Train with early stopping
        early_stop = tf.keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True
        )
        
        validation_data = (X_test, X_test) if X_test is not None else None
        
        history = self.autoencoder_model.fit(
            X_train_val, X_train_val,
            epochs=epochs,
            batch_size=32,
            validation_data=validation_data,
            callbacks=[early_stop] if validation_data else [],
            verbose=0
        )
        
        print("✅ Autoencoder training complete!")
        
        return self.autoencoder_model
    
    # ==================== MODEL EVALUATION ====================
    
    def evaluate_xgboost(self, X_test, y_test):
        """
        Comprehensive evaluation of XGBoost model
        """
        print("\n📊 Evaluating XGBoost Model...")
        
        # Predictions
        y_pred = self.xgboost_model.predict(X_test)
        y_pred_proba = self.xgboost_model.predict_proba(X_test)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc_score = roc_auc_score(y_test, y_pred_proba)
        cm = confusion_matrix(y_test, y_pred)
        
        self.metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'auc_roc': auc_score,
            'confusion_matrix': cm.tolist(),
            'true_negatives': int(cm[0, 0]),
            'false_positives': int(cm[0, 1]),
            'false_negatives': int(cm[1, 0]),
            'true_positives': int(cm[1, 1])
        }
        
        print(f"   Accuracy:  {accuracy:.4f}")
        print(f"   Precision: {precision:.4f}")
        print(f"   Recall:    {recall:.4f}")
        print(f"   F1-Score:  {f1:.4f}")
        print(f"   AUC-ROC:   {auc_score:.4f}")
        print(f"\n   Confusion Matrix:")
        print(f"   [[{cm[0,0]} {cm[0,1]}]")
        print(f"    [{cm[1,0]} {cm[1,1]}]]")
        print(f"\n{classification_report(y_test, y_pred, zero_division=0)}")
        
        return self.metrics
    
    def cross_validate_model(self, X, y, cv_folds=5):
        """
        5-fold cross-validation
        """
        print(f"\n🔄 Performing {cv_folds}-Fold Cross-Validation...")
        
        skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=self.random_state)
        
        scores = {
            'accuracy': [],
            'precision': [],
            'recall': [],
            'f1': [],
            'auc': []
        }
        
        for fold, (train_idx, val_idx) in enumerate(skf.split(X, y), 1):
            X_train_fold, X_val_fold = X[train_idx], X[val_idx]
            y_train_fold, y_val_fold = y[train_idx], y[val_idx]
            
            # Balance and train
            X_train_balanced, y_train_balanced = self.handle_class_imbalance(X_train_fold, y_train_fold)
            
            model = xgb.XGBClassifier(
                n_estimators=150,
                max_depth=7,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=self.random_state,
                scale_pos_weight=(y_train_balanced == 0).sum() / (y_train_balanced == 1).sum(),
                verbosity=0
            )
            
            model.fit(X_train_balanced, y_train_balanced, verbose=False)
            
            # Evaluate
            y_pred = model.predict(X_val_fold)
            y_pred_proba = model.predict_proba(X_val_fold)[:, 1]
            
            scores['accuracy'].append(accuracy_score(y_val_fold, y_pred))
            scores['precision'].append(precision_score(y_val_fold, y_pred, zero_division=0))
            scores['recall'].append(recall_score(y_val_fold, y_pred, zero_division=0))
            scores['f1'].append(f1_score(y_val_fold, y_pred, zero_division=0))
            scores['auc'].append(roc_auc_score(y_val_fold, y_pred_proba))
            
            print(f"   Fold {fold}: Accuracy={scores['accuracy'][-1]:.4f}, F1={scores['f1'][-1]:.4f}")
        
        print(f"\n   Mean Accuracy:  {np.mean(scores['accuracy']):.4f} ± {np.std(scores['accuracy']):.4f}")
        print(f"   Mean Precision: {np.mean(scores['precision']):.4f} ± {np.std(scores['precision']):.4f}")
        print(f"   Mean Recall:    {np.mean(scores['recall']):.4f} ± {np.std(scores['recall']):.4f}")
        print(f"   Mean F1-Score:  {np.mean(scores['f1']):.4f} ± {np.std(scores['f1']):.4f}")
        print(f"   Mean AUC-ROC:   {np.mean(scores['auc']):.4f} ± {np.std(scores['auc']):.4f}")
        
        return scores
    
    # ==================== FEATURE IMPORTANCE ====================
    
    def get_feature_importance(self):
        """
        Extract feature importance from XGBoost model
        """
        if self.xgboost_model is None:
            print("⚠️  XGBoost model not trained yet!")
            return None
        
        importance = self.xgboost_model.feature_importances_
        importance_dict = dict(zip(self.feature_names, importance))
        importance_dict = dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
        
        print("\n🎯 Top 10 Feature Importance:")
        for i, (feature, score) in enumerate(list(importance_dict.items())[:10], 1):
            print(f"   {i}. {feature}: {score:.4f}")
        
        return importance_dict
    
    # ==================== MODEL PERSISTENCE ====================
    
    def save_models(self, model_dir='backend/ml/models'):
        """
        Save all trained models to disk
        """
        import os
        os.makedirs(model_dir, exist_ok=True)
        
        print(f"\n💾 Saving models to {model_dir}...")
        
        # Save XGBoost
        joblib.dump(self.xgboost_model, f'{model_dir}/xgboost_model.pkl')
        
        # Save Isolation Forest
        joblib.dump(self.isolation_forest_model, f'{model_dir}/isolation_forest_model.pkl')
        
        # Save Autoencoder
        self.autoencoder_model.save(f'{model_dir}/autoencoder_model.h5')
        
        # Save Scaler
        joblib.dump(self.scaler, f'{model_dir}/scaler.pkl')
        
        # Save Label Encoders
        joblib.dump(self.label_encoders, f'{model_dir}/label_encoders.pkl')
        
        # Save metrics
        with open(f'{model_dir}/metrics.json', 'w') as f:
            json.dump(self.metrics, f, indent=2)
        
        print("✅ All models saved successfully!")
    
    def load_models(self, model_dir='backend/ml/models'):
        """
        Load trained models from disk
        """
        print(f"\n📂 Loading models from {model_dir}...")
        
        self.xgboost_model = joblib.load(f'{model_dir}/xgboost_model.pkl')
        self.isolation_forest_model = joblib.load(f'{model_dir}/isolation_forest_model.pkl')
        self.autoencoder_model = tf.keras.models.load_model(f'{model_dir}/autoencoder_model.h5')
        self.scaler = joblib.load(f'{model_dir}/scaler.pkl')
        self.label_encoders = joblib.load(f'{model_dir}/label_encoders.pkl')
        
        with open(f'{model_dir}/metrics.json', 'r') as f:
            self.metrics = json.load(f)
        
        print("✅ All models loaded successfully!")


# ==================== TRAINING SCRIPT ====================

def train_complete_pipeline(dataset_path=None):
    """
    Complete training pipeline from raw data to saved models
    """
    print("="*70)
    print("🔥 FRAUD DETECTION ML PIPELINE - COMPLETE TRAINING")
    print("="*70)
    
    # Initialize pipeline
    pipeline = FraudDetectionMLPipeline(random_state=42)
    
    # Load data
    df = pipeline.load_kaggle_dataset(dataset_path)
    
    # Preprocess
    X, y = pipeline.preprocess_data(df, is_training=True)
    
    # Train-validation-test split
    print("\n📋 Splitting data: 70% train, 15% validation, 15% test")
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )
    
    print(f"   Train: {X_train.shape[0]} samples")
    print(f"   Validation: {X_val.shape[0]} samples")
    print(f"   Test: {X_test.shape[0]} samples")
    
    # Train models
    pipeline.train_xgboost_model(X_train, y_train, X_val, y_val)
    pipeline.train_isolation_forest(X_train)
    pipeline.train_autoencoder(X_train, X_val, epochs=50)
    
    # Evaluate
    pipeline.evaluate_xgboost(X_test, y_test)
    
    # Cross-validation
    pipeline.cross_validate_model(X, y, cv_folds=5)
    
    # Feature importance
    pipeline.get_feature_importance()
    
    # Save models
    pipeline.save_models()
    
    print("\n" + "="*70)
    print("✅ TRAINING PIPELINE COMPLETE!")
    print("="*70)
    
    return pipeline


if __name__ == "__main__":
    # Starting point for training
    # User should provide Kaggle dataset or download it first
    
    print("""
    📚 TO RUN THIS SCRIPT:
    
    1. Download Kaggle Credit Card Fraud Dataset:
       - Visit: https://www.kaggle.com/mlg-ulb/creditcardfraud
       - Download creditcard.csv
       - Place in: data/creditcard.csv
    
    2. Install dependencies:
       pip install -r requirements.txt
    
    3. Run training:
       python backend/ml/train_ml_model.py
    
    Or import and run programmatically:
       from backend.ml.train_ml_model import train_complete_pipeline
       pipeline = train_complete_pipeline('data/creditcard.csv')
    """)
