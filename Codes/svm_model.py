from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report
import joblib
from data_preprocessing import get_ml_data

def save_results_to_file(model_name, accuracy, report, label_encoder, filename='output_results.txt'):
    with open(filename, 'a') as f:
        f.write(f"\n{'='*50}\n")
        f.write(f"Model: {model_name}\n")
        f.write(f"Classes: {list(label_encoder.classes_)}\n")
        f.write(f"Accuracy: {accuracy}\n")
        f.write(f"Classification Report:\n{report}\n")
        f.write(f"{'='*50}\n")

def train_svm(data_dir):
    X_train, X_test, y_train, y_test, label_encoder, tfidf = get_ml_data(data_dir)
    
    # SVM with TF-IDF features (no PCA needed for sparse TF-IDF)
    svm = SVC(kernel='linear', C=1.0, random_state=42)
    svm.fit(X_train, y_train)
    
    y_pred = svm.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=label_encoder.classes_)
    
    print(f"SVM Accuracy: {accuracy}")
    print(report)
    
    # Save results to output file
    save_results_to_file('SVM (Support Vector Machine)', accuracy, report, label_encoder)
    
    # Save model
    joblib.dump(svm, 'svm_model.pkl')
    
    return svm, accuracy

if __name__ == "__main__":
    data_dir = 'Dataset'  # BBC News dataset folder
    train_svm(data_dir)