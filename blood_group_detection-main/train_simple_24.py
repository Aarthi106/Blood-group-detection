#!/usr/bin/env python3
"""
Simple 24-Epoch Blood Group Detection Training
No external dependencies, just 24 epochs maximum
"""

import os
import sys
import cv2
import numpy as np
import glob
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.utils import class_weight
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Conv2D, MaxPooling2D, Flatten, Dropout, BatchNormalization
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

class Simple24EpochTrainer:
    """Simple trainer with 24 epochs maximum"""
    
    def __init__(self, dataset_path='dataset', model_save_path='models'):
        self.dataset_path = dataset_path
        self.model_save_path = model_save_path
        self.image_size = (128, 128)
        self.blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        self.num_classes = len(self.blood_groups)
        self.max_epochs = 24  # Fixed 24 epochs
        self.batch_size = 16
        
        # Create directories
        os.makedirs(self.dataset_path, exist_ok=True)
        os.makedirs(self.model_save_path, exist_ok=True)
        
    def load_bmp_dataset(self):
        """Load BMP dataset"""
        print("🔍 Loading BMP dataset...")
        
        if not os.path.exists(self.dataset_path):
            print("❌ Dataset not found!")
            print(f"💡 Create dataset folder with structure:")
            print("   dataset/A+/")
            print("   dataset/A-/")
            print("   ...")
            return None, None, None, None
            
        images = []
        labels = []
        
        for class_idx, blood_group in enumerate(self.blood_groups):
            class_path = os.path.join(self.dataset_path, blood_group)
            if not os.path.exists(class_path):
                print(f"⚠️  No folder for {blood_group}")
                continue
                
            bmp_files = glob.glob(os.path.join(class_path, '*.bmp'))
            print(f"📁 Found {len(bmp_files)} BMP images for {blood_group}")
            
            for img_file in bmp_files:
                try:
                    img = cv2.imread(img_file, cv2.IMREAD_GRAYSCALE)
                    if img is None:
                        continue
                        
                    img = cv2.resize(img, self.image_size)
                    img = img.astype(np.float32) / 255.0
                    
                    images.append(img)
                    labels.append(blood_group)
                    
                except Exception as e:
                    print(f"⚠️  Error loading {img_file}: {e}")
                    continue
        
        if not images:
            print("❌ No valid images loaded!")
            return None, None, None, None
            
        print(f"✅ Loaded {len(images)} images")
        
        X = np.array(images)
        y = np.array(labels)
        X = X.reshape(X.shape[0], X.shape[1], X.shape[2], 1)
        
        # Encode labels
        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)
        y_categorical = to_categorical(y_encoded, num_classes=self.num_classes)
        
        return X, y_categorical, y_encoded, label_encoder
    
    def create_model(self):
        """Create CNN model"""
        print("🧠 Creating CNN model...")
        
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(*self.image_size, 1)),
            BatchNormalization(),
            Conv2D(32, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            Dropout(0.25),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            Dropout(0.35),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            Dropout(0.4),
            
            Flatten(),
            Dense(256, activation='relu'),
            BatchNormalization(),
            Dropout(0.5),
            Dense(128, activation='relu'),
            BatchNormalization(),
            Dropout(0.4),
            Dense(self.num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        model.summary()
        return model
    
    def train_model(self, X, y):
        """Train model for maximum 24 epochs"""
        print(f"🏋 Training for maximum {self.max_epochs} epochs...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"📊 Training: {X_train.shape}, Testing: {X_test.shape}")
        
        # Calculate class weights
        class_weights = class_weight.compute_class_weight(
            'balanced',
            classes=np.unique(np.argmax(y_train, axis=1)),
            y=np.argmax(y_train, axis=1)
        )
        class_weights_dict = dict(enumerate(class_weights))
        
        # Create model
        model = self.create_model()
        
        # Callbacks
        early_stopping = EarlyStopping(
            monitor='val_accuracy',
            patience=8,
            restore_best_weights=True,
            verbose=1,
            mode='max'
        )
        
        reduce_lr = ReduceLROnPlateau(
            monitor='val_accuracy',
            factor=0.5,
            patience=4,
            min_lr=0.00001,
            verbose=1,
            mode='max'
        )
        
        # Train
        print(f"🎯 Training starts - Max {self.max_epochs} epochs")
        history = model.fit(
            X_train, y_train,
            epochs=self.max_epochs,
            batch_size=self.batch_size,
            validation_data=(X_test, y_test),
            class_weight=class_weights_dict,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Evaluate
        y_pred = model.predict(X_test, batch_size=self.batch_size)
        y_pred_classes = np.argmax(y_pred, axis=1)
        y_test_classes = np.argmax(y_test, axis=1)
        
        accuracy = np.mean(y_pred_classes == y_test_classes)
        
        print(f"✅ Training completed!")
        print(f"📈 Final accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)")
        
        return model, history, accuracy
    
    def save_model(self, model, accuracy, label_encoder):
        """Save model"""
        print("💾 Saving model...")
        
        model_filename = f"blood_group_24_epochs_{accuracy:.0f}.h5"
        model_path = os.path.join(self.model_save_path, model_filename)
        
        model.save(model_path)
        
        # Save label encoder
        import pickle
        encoder_path = os.path.join(self.model_save_path, 'label_encoder_24.pkl')
        with open(encoder_path, 'wb') as f:
            pickle.dump(label_encoder, f)
        
        # Save info
        info_path = os.path.join(self.model_save_path, 'training_info_24.txt')
        with open(info_path, 'w') as f:
            f.write(f"Model: {model_filename}\n")
            f.write(f"Accuracy: {accuracy:.4f}\n")
            f.write(f"Max Epochs: {self.max_epochs}\n")
            f.write(f"Batch Size: {self.batch_size}\n")
            f.write(f"Training Date: {datetime.now()}\n")
            f.write(f"Encoder: {encoder_path}\n")
        
        print(f"✅ Model saved: {model_path}")
        print(f"✅ Encoder saved: {encoder_path}")
        
        return model_path

def main():
    """Main training function"""
    print("🩸 Simple 24-Epoch Blood Group Training")
    print("=" * 50)
    
    trainer = Simple24EpochTrainer()
    
    # Load dataset
    X, y, y_encoded, label_encoder = trainer.load_bmp_dataset()
    
    if X is None:
        print("❌ Cannot train without dataset!")
        return
    
    # Train model
    model, history, accuracy = trainer.train_model(X, y)
    
    # Save model
    trainer.save_model(model, accuracy, label_encoder)
    
    print("\n🎉 Training completed!")
    print(f"📁 Model saved in: {trainer.model_save_path}")
    print(f"🎯 Accuracy: {accuracy:.1f}%")
    print(f"⏱️  Max epochs used: {trainer.max_epochs}")
    print("🚀 Ready for blood group detection!")

if __name__ == "__main__":
    main()
