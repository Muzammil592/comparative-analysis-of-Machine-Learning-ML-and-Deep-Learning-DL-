import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
import re

def clean_text(text):
    """Clean and preprocess text data"""
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def load_dataset(data_dir):
    """Load BBC News dataset from CSV files"""
    train_df = pd.read_csv(f"{data_dir}/BBC News Train.csv")
    
    # Clean text
    train_df['Text'] = train_df['Text'].apply(clean_text)
    
    # Encode labels
    label_encoder = LabelEncoder()
    train_df['Label'] = label_encoder.fit_transform(train_df['Category'])
    
    X = train_df['Text'].values
    y = train_df['Label'].values
    
    # Split into train and test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    return X_train, X_test, y_train, y_test, label_encoder

def get_ml_data(data_dir, max_features=5000):
    """Get data for traditional ML models (TF-IDF features)"""
    X_train, X_test, y_train, y_test, label_encoder = load_dataset(data_dir)
    
    # TF-IDF Vectorization
    tfidf = TfidfVectorizer(max_features=max_features, stop_words='english')
    X_train_tfidf = tfidf.fit_transform(X_train)
    X_test_tfidf = tfidf.transform(X_test)
    
    return X_train_tfidf, X_test_tfidf, y_train, y_test, label_encoder, tfidf

def get_dl_data(data_dir, max_words=10000, max_len=200):
    """Get data for deep learning models (tokenized sequences)"""
    # Import TensorFlow only when needed for DL models
    from tensorflow.keras.preprocessing.text import Tokenizer
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    
    X_train, X_test, y_train, y_test, label_encoder = load_dataset(data_dir)
    
    # Tokenization
    tokenizer = Tokenizer(num_words=max_words, oov_token='<OOV>')
    tokenizer.fit_on_texts(X_train)
    
    X_train_seq = tokenizer.texts_to_sequences(X_train)
    X_test_seq = tokenizer.texts_to_sequences(X_test)
    
    # Padding
    X_train_pad = pad_sequences(X_train_seq, maxlen=max_len, padding='post', truncating='post')
    X_test_pad = pad_sequences(X_test_seq, maxlen=max_len, padding='post', truncating='post')
    
    num_classes = len(label_encoder.classes_)
    
    return X_train_pad, X_test_pad, y_train, y_test, label_encoder, tokenizer, num_classes