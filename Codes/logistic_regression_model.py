from sklearn.linear_model import LogisticRegression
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

def train_logistic_regression(data_dir):
    X_train, X_test, y_train, y_test, label_encoder, tfidf = get_ml_data(data_dir)
    
    # Logistic Regression with TF-IDF features
    lr = LogisticRegression(random_state=42, max_iter=1000, multi_class='multinomial')
    lr.fit(X_train, y_train)
    
    y_pred = lr.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=label_encoder.classes_)
    
    print(f"Logistic Regression Accuracy: {accuracy}")
    print(report)
    
    # Save results to output file
    save_results_to_file('Logistic Regression', accuracy, report, label_encoder)
    
    # Save model
    joblib.dump(lr, 'lr_model.pkl')
    
    return lr, accuracy

if __name__ == "__main__":
    data_dir = 'Dataset'  # BBC News dataset folder
    train_logistic_regression(data_dir)