import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Embedding, GRU, Dense, Dropout, Bidirectional, Input, Attention, GlobalAveragePooling1D, Concatenate
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.metrics import accuracy_score, classification_report
from data_preprocessing import get_dl_data
import numpy as np

def save_results_to_file(model_name, accuracy, report, label_encoder, filename='output_results.txt'):
    with open(filename, 'a') as f:
        f.write(f"\n{'='*50}\n")
        f.write(f"Model: {model_name}\n")
        f.write(f"Classes: {list(label_encoder.classes_)}\n")
        f.write(f"Accuracy: {accuracy}\n")
        f.write(f"Classification Report:\n{report}\n")
        f.write(f"{'='*50}\n")

def build_gru_attention_model(max_words, max_len, num_classes):
    """Build a Bidirectional GRU model with Attention for text classification"""
    inputs = Input(shape=(max_len,))
    
    # Embedding layer
    x = Embedding(max_words, 128, input_length=max_len)(inputs)
    
    # Bidirectional GRU layers
    x = Bidirectional(GRU(64, return_sequences=True))(x)
    x = Dropout(0.3)(x)
    x = Bidirectional(GRU(32, return_sequences=True))(x)
    
    # Self-Attention mechanism
    attention = Attention()([x, x])
    
    # Global pooling
    x = GlobalAveragePooling1D()(attention)
    
    # Dense layers
    x = Dense(64, activation='relu')(x)
    x = Dropout(0.5)(x)
    outputs = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=inputs, outputs=outputs)
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    return model

def train_gru_attention(data_dir, epochs=50):
    max_words = 10000
    max_len = 200
    
    X_train, X_test, y_train, y_test, label_encoder, tokenizer, num_classes = get_dl_data(data_dir, max_words, max_len)
    
    model = build_gru_attention_model(max_words, max_len, num_classes)
    
    early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)
    
    history = model.fit(X_train, y_train, epochs=epochs, batch_size=32,
                        validation_split=0.2, callbacks=[early_stop])
    
    y_pred = np.argmax(model.predict(X_test), axis=1)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=label_encoder.classes_)
    
    print(f"GRU + Attention Model Accuracy: {accuracy}")
    print(report)
    
    # Save results to output file
    save_results_to_file('GRU + Attention (Deep Learning)', accuracy, report, label_encoder)
    
    # Save model
    model.save('gru_attention_model.h5')
    
    return model, accuracy

if __name__ == "__main__":
    data_dir = 'Dataset'  # BBC News dataset folder
    train_gru_attention(data_dir)
    train_lstm(data_dir)