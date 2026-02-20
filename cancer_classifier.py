"""
Cancer Classification using Omics Data
Complete ML Pipeline with Feature Selection
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (accuracy_score, confusion_matrix, roc_curve, auc, 
                             classification_report, precision_recall_curve, f1_score,
                             precision_score, recall_score, matthews_corrcoef)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import json
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class CancerClassifier:
    def __init__(self, n_features=50, use_cv=True, n_folds=5, optimize_hyperparams=False):
        """
        Initialize Cancer Classifier
        Args:
            n_features: Number of top features to select (default: 50)
            use_cv: Whether to use cross-validation (default: True)
            n_folds: Number of folds for cross-validation (default: 5)
            optimize_hyperparams: Whether to perform hyperparameter tuning (default: False)
        """
        self.n_features = n_features
        self.use_cv = use_cv
        self.n_folds = n_folds
        self.optimize_hyperparams = optimize_hyperparams
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.selector = None
        self.models = {}
        self.results = {}
        self.cv_scores = {}
        self.feature_names = None
        self.selected_features = None
        self.best_params = {}
        self.feature_correlations = None
        self.training_history = {
            'timestamp': None,
            'n_samples': None,
            'n_features_original': None,
            'n_features_selected': None
        }
        
    def load_data(self, filepath):
        """
        Step 1: Load Dataset
        """
        print("="*60)
        print("STEP 1: Loading Dataset")
        print("="*60)
        
        df = pd.read_csv(filepath)
        print(f"✅ Dataset loaded successfully!")
        print(f"📊 Shape: {df.shape[0]} samples × {df.shape[1]-1} genes")
        
        # Separate features and labels
        if 'label' in df.columns:
            X = df.drop('label', axis=1)
            y = df['label']
        elif 'Label' in df.columns:
            X = df.drop('Label', axis=1)
            y = df['Label']
        else:
            # Assume last column is label
            X = df.iloc[:, :-1]
            y = df.iloc[:, -1]
        
        self.feature_names = X.columns.tolist()
        print(f"📌 Classes: {y.unique()}")
        
        return X, y
    
    def preprocess_data(self, X, y):
        """
        Step 2: Data Preprocessing
        """
        print("\n" + "="*60)
        print("STEP 2: Data Preprocessing")
        print("="*60)
        
        # Handle missing values
        missing_before = X.isnull().sum().sum()
        if missing_before > 0:
            print(f"⚠️  Missing values found: {missing_before}")
            X = X.fillna(X.mean())
            print(f"✅ Missing values handled (filled with mean)")
        else:
            print(f"✅ No missing values found")
        
        # Label encoding
        y_encoded = self.label_encoder.fit_transform(y)
        print(f"✅ Labels encoded: {dict(enumerate(self.label_encoder.classes_))}")
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        print(f"✅ Train-Test Split:")
        print(f"   Training: {X_train.shape[0]} samples")
        print(f"   Testing: {X_test.shape[0]} samples")
        
        # Standardization
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        print(f"✅ StandardScaler applied")
        
        # Store training history
        self.training_history['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.training_history['n_samples'] = len(X)
        self.training_history['n_features_original'] = X.shape[1]
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def feature_selection(self, X_train, y_train, X_test):
        """
        Step 3: Feature Selection
        """
        print("\n" + "="*60)
        print("STEP 3: Feature Selection (IMPORTANT!)")
        print("="*60)
        
        original_features = X_train.shape[1]
        print(f"📊 Original features: {original_features}")
        
        # Method 1: SelectKBest
        print(f"\n🔍 Method 1: SelectKBest (ANOVA F-test)")
        self.selector = SelectKBest(f_classif, k=min(self.n_features, original_features))
        X_train_selected = self.selector.fit_transform(X_train, y_train)
        X_test_selected = self.selector.transform(X_test)
        
        # Get selected feature indices
        selected_indices = self.selector.get_support(indices=True)
        self.selected_features = [self.feature_names[i] for i in selected_indices]
        
        print(f"✅ Top {X_train_selected.shape[1]} features selected")
        
        # Method 2: Random Forest Feature Importance
        print(f"\n🔍 Method 2: Random Forest Feature Importance")
        rf_temp = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        rf_temp.fit(X_train, y_train)
        
        # Get feature importances
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': rf_temp.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.feature_importance_df = feature_importance
        
        print(f"✅ Feature importance calculated")
        print(f"\n🎯 Top 10 Most Important Features:")
        for idx, row in feature_importance.head(10).iterrows():
            print(f"   {row['feature']}: {row['importance']:.4f}")
        
        print(f"\n✨ Dimension Reduction: {original_features} → {X_train_selected.shape[1]} genes")
        
        # Store in training history
        self.training_history['n_features_selected'] = X_train_selected.shape[1]
        
        return X_train_selected, X_test_selected
    
    def train_models(self, X_train, y_train):
        """
        Step 4: Model Training
        """
        print("\n" + "="*60)
        print("STEP 4: Model Training")
        print("="*60)
        
        # Initialize models
        self.models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            'SVM': SVC(kernel='rbf', probability=True, random_state=42),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'Naive Bayes': GaussianNB(),
            'KNN': KNeighborsClassifier(n_neighbors=5)
        }
        
        # Hyperparameter grids for tuning
        if self.optimize_hyperparams:
            param_grids = {
                'Logistic Regression': {'C': [0.01, 0.1, 1, 10]},
                'Random Forest': {'n_estimators': [50, 100, 200], 'max_depth': [10, 20, None]},
                'SVM': {'C': [0.1, 1, 10], 'gamma': ['scale', 'auto']},
                'Gradient Boosting': {'n_estimators': [50, 100], 'learning_rate': [0.01, 0.1]},
                'KNN': {'n_neighbors': [3, 5, 7]}
            }
        
        print(f"🤖 Training {len(self.models)} models...\n")
        
        # Train each model
        for name, model in self.models.items():
            print(f"Training {name}...", end=" ")
            
            # Hyperparameter tuning if enabled
            if self.optimize_hyperparams and name in param_grids:
                grid_search = GridSearchCV(
                    model, param_grids[name], cv=3, scoring='accuracy', n_jobs=-1
                )
                grid_search.fit(X_train, y_train)
                self.models[name] = grid_search.best_estimator_
                self.best_params[name] = grid_search.best_params_
                print(f"✅ (Optimized: {grid_search.best_params_})")
            else:
                model.fit(X_train, y_train)
                print("✅")
            
            # Cross-validation
            if self.use_cv:
                cv = StratifiedKFold(n_splits=self.n_folds, shuffle=True, random_state=42)
                cv_scores = cross_val_score(self.models[name], X_train, y_train, cv=cv, scoring='accuracy')
                self.cv_scores[name] = {
                    'mean': cv_scores.mean(),
                    'std': cv_scores.std(),
                    'scores': cv_scores
                }
        
        print(f"\n✅ All models trained successfully!")
        
        # Display CV scores if available
        if self.use_cv:
            print(f"\n📊 Cross-Validation Scores ({self.n_folds}-Fold):")
            for name, scores in self.cv_scores.items():
                print(f"   {name}: {scores['mean']*100:.2f}% (±{scores['std']*100:.2f}%)")
        
        # Create ensemble model
        print(f"\n🔗 Creating Ensemble Model (Voting Classifier)...")
        self.models['Ensemble (Voting)'] = VotingClassifier(
            estimators=[
                ('lr', self.models['Logistic Regression']),
                ('rf', self.models['Random Forest']),
                ('gb', self.models['Gradient Boosting'])
            ],
            voting='soft'
        )
        self.models['Ensemble (Voting)'].fit(X_train, y_train)
        print("✅ Ensemble model created")
        
    def evaluate_models(self, X_test, y_test):
        """
        Step 5: Model Evaluation
        """
        print("\n" + "="*60)
        print("STEP 5: Model Evaluation")
        print("="*60)
        
        self.results = {}
        
        for name, model in self.models.items():
            # Predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
            
            # Metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            mcc = matthews_corrcoef(y_test, y_pred)
            cm = confusion_matrix(y_test, y_pred)
            
            # ROC curve
            if y_pred_proba is not None:
                fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
                roc_auc = auc(fpr, tpr)
            else:
                fpr, tpr, roc_auc = None, None, None
            
            self.results[name] = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'mcc': mcc,
                'confusion_matrix': cm,
                'fpr': fpr,
                'tpr': tpr,
                'roc_auc': roc_auc,
                'predictions': y_pred,
                'probabilities': y_pred_proba,
                'cv_score': self.cv_scores.get(name, {}).get('mean', None)
            }
            
            print(f"\n📊 {name}")
            print(f"   Accuracy:  {accuracy*100:.2f}%")
            print(f"   Precision: {precision*100:.2f}%")
            print(f"   Recall:    {recall*100:.2f}%")
            print(f"   F1-Score:  {f1*100:.2f}%")
            print(f"   MCC:       {mcc:.4f}")
            if roc_auc:
                print(f"   ROC-AUC:   {roc_auc:.4f}")
            if name in self.cv_scores:
                print(f"   CV-Score:  {self.cv_scores[name]['mean']*100:.2f}% (±{self.cv_scores[name]['std']*100:.2f}%)")
        
        # Print comparison
        print(f"\n" + "="*60)
        print("MODEL COMPARISON")
        print("="*60)
        
        comparison_df = pd.DataFrame({
            'Model': list(self.results.keys()),
            'Accuracy (%)': [r['accuracy']*100 for r in self.results.values()],
            'Precision (%)': [r['precision']*100 for r in self.results.values()],
            'Recall (%)': [r['recall']*100 for r in self.results.values()],
            'F1-Score (%)': [r['f1_score']*100 for r in self.results.values()],
            'ROC-AUC': [r['roc_auc'] if r['roc_auc'] else 0 for r in self.results.values()]
        }).sort_values('Accuracy (%)', ascending=False)
        
        print(comparison_df.to_string(index=False))
        
        return comparison_df
    
    def plot_results(self, save_dir='results'):
        """
        Generate visualization plots
        """
        import os
        os.makedirs(save_dir, exist_ok=True)
        
        print(f"\n📈 Generating plots...")
        
        # 1. Confusion Matrices (top 4 models)
        top_models = sorted(self.results.items(), key=lambda x: x[1]['accuracy'], reverse=True)[:4]
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        axes = axes.flatten()
        
        for idx, (name, result) in enumerate(top_models):
            sns.heatmap(result['confusion_matrix'], annot=True, fmt='d', 
                       cmap='Blues', ax=axes[idx])
            axes[idx].set_title(f'{name}\nAccuracy: {result["accuracy"]*100:.2f}%')
            axes[idx].set_xlabel('Predicted')
            axes[idx].set_ylabel('Actual')
        
        plt.tight_layout()
        plt.savefig(f'{save_dir}/confusion_matrices.png', dpi=300, bbox_inches='tight')
        print(f"✅ Confusion matrices saved")
        plt.close()
        
        # 2. ROC Curves
        plt.figure(figsize=(10, 8))
        for name, result in self.results.items():
            if result['fpr'] is not None and result['tpr'] is not None:
                plt.plot(result['fpr'], result['tpr'], 
                        label=f"{name} (AUC = {result['roc_auc']:.3f})", linewidth=2)
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curves - Model Comparison', fontsize=14, fontweight='bold')
        plt.legend(loc='lower right', fontsize=10)
        plt.grid(alpha=0.3)
        plt.savefig(f'{save_dir}/roc_curves.png', dpi=300, bbox_inches='tight')
        print(f"✅ ROC curves saved")
        plt.close()
        
        # 3. Feature Importance (Top 20)
        plt.figure(figsize=(12, 8))
        top_features = self.feature_importance_df.head(20)
        plt.barh(range(len(top_features)), top_features['importance'], 
                color='steelblue', alpha=0.8)
        plt.yticks(range(len(top_features)), top_features['feature'])
        plt.xlabel('Importance Score', fontsize=12)
        plt.title('Top 20 Most Important Features (Random Forest)', 
                 fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(f'{save_dir}/feature_importance.png', dpi=300, bbox_inches='tight')
        print(f"✅ Feature importance plot saved")
        plt.close()
        
        # 4. Model Comparison Bar Chart
        comparison_data = {
            'Model': list(self.results.keys()),
            'Accuracy': [r['accuracy']*100 for r in self.results.values()]
        }
        
        plt.figure(figsize=(12, 6))
        colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(comparison_data['Model'])))
        bars = plt.bar(comparison_data['Model'], comparison_data['Accuracy'], 
                      color=colors, alpha=0.8)
        plt.ylabel('Accuracy (%)', fontsize=12)
        plt.title('Model Accuracy Comparison', fontsize=14, fontweight='bold')
        plt.ylim(0, 105)
        plt.xticks(rotation=45, ha='right')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'{save_dir}/model_comparison.png', dpi=300, bbox_inches='tight')
        print(f"✅ Model comparison chart saved")
        plt.close()
        
        print(f"\n✅ All plots saved in '{save_dir}/' folder")
    
    def analyze_feature_correlations(self, X, save_dir='results'):
        """
        Analyze correlations between selected features
        """
        print(f"\n🔬 Analyzing feature correlations...")
        
        os.makedirs(save_dir, exist_ok=True)
        
        # Get selected features
        if self.selected_features and len(self.selected_features) <= 30:
            # Create correlation matrix
            feature_data = pd.DataFrame(X, columns=self.feature_names)
            selected_data = feature_data[self.selected_features[:30]]  # Top 30 for visualization
            
            self.feature_correlations = selected_data.corr()
            
            # Plot correlation heatmap
            plt.figure(figsize=(12, 10))
            sns.heatmap(self.feature_correlations, annot=False, cmap='coolwarm', 
                       center=0, linewidths=0.5, cbar_kws={'label': 'Correlation'})
            plt.title('Feature Correlation Heatmap (Top 30 Features)', fontsize=14, fontweight='bold')
            plt.tight_layout()
            plt.savefig(f'{save_dir}/feature_correlations.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"✅ Feature correlation analysis saved")
            
            # Find highly correlated pairs
            high_corr_pairs = []
            for i in range(len(self.feature_correlations.columns)):
                for j in range(i+1, len(self.feature_correlations.columns)):
                    if abs(self.feature_correlations.iloc[i, j]) > 0.7:
                        high_corr_pairs.append({
                            'Feature 1': self.feature_correlations.columns[i],
                            'Feature 2': self.feature_correlations.columns[j],
                            'Correlation': self.feature_correlations.iloc[i, j]
                        })
            
            if high_corr_pairs:
                print(f"\n⚠️  Found {len(high_corr_pairs)} highly correlated feature pairs (|r| > 0.7)")
            
            return high_corr_pairs
        else:
            print("⚠️  Too many features for correlation analysis")
            return []
    
    def save_model(self, output_dir='saved_models'):
        """
        Save trained model and preprocessing objects
        """
        print(f"\n💾 Saving model...")
        
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save best model
        best_model_name, best_model = self.get_best_model()
        model_path = f'{output_dir}/best_model_{timestamp}.pkl'
        joblib.dump(best_model, model_path)
        
        # Save preprocessing objects
        preprocess_path = f'{output_dir}/preprocessing_{timestamp}.pkl'
        joblib.dump({
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'selector': self.selector,
            'feature_names': self.feature_names,
            'selected_features': self.selected_features
        }, preprocess_path)
        
        # Save metadata
        metadata = {
            'timestamp': timestamp,
            'best_model': best_model_name,
            'n_features': self.n_features,
            'accuracy': self.results[best_model_name]['accuracy'],
            'training_samples': self.training_history['n_samples'],
            'original_features': self.training_history['n_features_original'],
            'selected_features': self.training_history['n_features_selected']
        }
        
        metadata_path = f'{output_dir}/metadata_{timestamp}.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print(f"✅ Model saved:")
        print(f"   Model: {model_path}")
        print(f"   Preprocessing: {preprocess_path}")
        print(f"   Metadata: {metadata_path}")
        
        return model_path, preprocess_path, metadata_path
    
    @staticmethod
    def load_model(model_path, preprocess_path):
        """
        Load saved model and preprocessing objects
        """
        print(f"\n📂 Loading model...")
        
        classifier = CancerClassifier()
        
        # Load model
        best_model = joblib.load(model_path)
        classifier.models = {'Loaded Model': best_model}
        
        # Load preprocessing
        preprocess_data = joblib.load(preprocess_path)
        classifier.scaler = preprocess_data['scaler']
        classifier.label_encoder = preprocess_data['label_encoder']
        classifier.selector = preprocess_data['selector']
        classifier.feature_names = preprocess_data['feature_names']
        classifier.selected_features = preprocess_data['selected_features']
        
        print(f"✅ Model loaded successfully")
        
        return classifier
    
    def predict_batch(self, batch_data_path, output_path='batch_predictions.csv'):
        """
        Make predictions on a batch of samples
        """
        print(f"\n🔮 Making batch predictions...")
        
        # Load batch data
        df_batch = pd.read_csv(batch_data_path)
        print(f"📊 Loaded {len(df_batch)} samples")
        
        # Get best model
        best_model_name, best_model = self.get_best_model()
        
        # Preprocess
        X_batch_scaled = self.scaler.transform(df_batch)
        X_batch_selected = self.selector.transform(X_batch_scaled)
        
        # Predict
        predictions = best_model.predict(X_batch_selected)
        probabilities = best_model.predict_proba(X_batch_selected)
        
        # Create results DataFrame
        results_df = pd.DataFrame({
            'Sample_ID': [f'Sample_{i+1}' for i in range(len(predictions))],
            'Prediction': self.label_encoder.inverse_transform(predictions),
            'Confidence (%)': [max(prob)*100 for prob in probabilities],
            'Class_0_Probability': probabilities[:, 0],
            'Class_1_Probability': probabilities[:, 1]
        })
        
        # Add class names
        class_names = self.label_encoder.classes_
        results_df.rename(columns={
            'Class_0_Probability': f'{class_names[0]}_Probability (%)',
            'Class_1_Probability': f'{class_names[1]}_Probability (%)'
        }, inplace=True)
        
        results_df[f'{class_names[0]}_Probability (%)'] *= 100
        results_df[f'{class_names[1]}_Probability (%)'] *= 100
        
        # Save results
        results_df.to_csv(output_path, index=False)
        
        print(f"✅ Batch predictions saved to: {output_path}")
        print(f"\n📊 Prediction Summary:")
        print(results_df['Prediction'].value_counts())
        
        return results_df
    
    def export_detailed_report(self, output_path='model_report.txt'):
        """
        Export detailed text report of model performance
        """
        print(f"\n📝 Generating detailed report...")
        
        with open(output_path, 'w') as f:
            f.write("="*80 + "\n")
            f.write("CANCER CLASSIFICATION MODEL - DETAILED REPORT\n")
            f.write("="*80 + "\n\n")
            
            # Training information
            f.write("TRAINING INFORMATION\n")
            f.write("-"*80 + "\n")
            f.write(f"Timestamp: {self.training_history['timestamp']}\n")
            f.write(f"Number of Samples: {self.training_history['n_samples']}\n")
            f.write(f"Original Features: {self.training_history['n_features_original']}\n")
            f.write(f"Selected Features: {self.training_history['n_features_selected']}\n")
            f.write(f"Feature Selection Method: SelectKBest + Random Forest\n\n")
            
            # Model performance
            f.write("MODEL PERFORMANCE COMPARISON\n")
            f.write("-"*80 + "\n")
            f.write(f"{'Model':<25} {'Accuracy':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12}\n")
            f.write("-"*80 + "\n")
            
            for name, result in self.results.items():
                f.write(f"{name:<25} {result['accuracy']*100:>10.2f}% {result['precision']*100:>10.2f}% "
                       f"{result['recall']*100:>10.2f}% {result['f1_score']*100:>10.2f}%\n")
            
            f.write("\n")
            
            # Best model details
            best_model_name, _ = self.get_best_model()
            f.write("BEST MODEL\n")
            f.write("-"*80 + "\n")
            f.write(f"Model: {best_model_name}\n")
            f.write(f"Accuracy: {self.results[best_model_name]['accuracy']*100:.2f}%\n")
            f.write(f"Precision: {self.results[best_model_name]['precision']*100:.2f}%\n")
            f.write(f"Recall: {self.results[best_model_name]['recall']*100:.2f}%\n")
            f.write(f"F1-Score: {self.results[best_model_name]['f1_score']*100:.2f}%\n")
            f.write(f"MCC: {self.results[best_model_name]['mcc']:.4f}\n")
            if self.results[best_model_name]['roc_auc']:
                f.write(f"ROC-AUC: {self.results[best_model_name]['roc_auc']:.4f}\n")
            f.write("\n")
            
            # Cross-validation scores
            if self.cv_scores:
                f.write("CROSS-VALIDATION SCORES\n")
                f.write("-"*80 + "\n")
                for name, scores in self.cv_scores.items():
                    f.write(f"{name}: {scores['mean']*100:.2f}% (±{scores['std']*100:.2f}%)\n")
                f.write("\n")
            
            # Hyperparameters
            if self.best_params:
                f.write("OPTIMIZED HYPERPARAMETERS\n")
                f.write("-"*80 + "\n")
                for name, params in self.best_params.items():
                    f.write(f"{name}: {params}\n")
                f.write("\n")
            
            # Top features
            f.write("TOP 20 MOST IMPORTANT FEATURES\n")
            f.write("-"*80 + "\n")
            for idx, row in self.feature_importance_df.head(20).iterrows():
                f.write(f"{row['feature']:<30} {row['importance']:.6f}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*80 + "\n")
        
        print(f"✅ Detailed report saved to: {output_path}")
        
        return output_path
    
    def get_best_model(self):
        """Get the best performing model"""
        best_model_name = max(self.results.items(), 
                             key=lambda x: x[1]['accuracy'])[0]
        return best_model_name, self.models[best_model_name]
    
    def predict_new_sample(self, sample_data):
        """Predict on new sample"""
        best_model_name, best_model = self.get_best_model()
        
        # Preprocess
        sample_scaled = self.scaler.transform(sample_data)
        sample_selected = self.selector.transform(sample_scaled)
        
        # Predict
        prediction = best_model.predict(sample_selected)
        probability = best_model.predict_proba(sample_selected)
        
        predicted_label = self.label_encoder.inverse_transform(prediction)
        
        return predicted_label[0], probability[0]


def main():
    """
    Main execution function
    """
    print("\n" + "="*60)
    print("🧬 CANCER CLASSIFICATION PROJECT")
    print("   Using Machine Learning on Omics Data")
    print("   Enhanced with Advanced Features")
    print("="*60)
    
    # Initialize classifier with enhanced features
    classifier = CancerClassifier(
        n_features=50,
        use_cv=True,
        n_folds=5,
        optimize_hyperparams=False  # Set to True for hyperparameter tuning (slower)
    )
    
    # Load data
    X, y = classifier.load_data('cancer_data.csv')
    
    # Preprocess
    X_train, X_test, y_train, y_test = classifier.preprocess_data(X, y)
    
    # Feature selection
    X_train_selected, X_test_selected = classifier.feature_selection(
        X_train, y_train, X_test
    )
    
    # Analyze feature correlations
    classifier.analyze_feature_correlations(X_train, save_dir='results')
    
    # Train models
    classifier.train_models(X_train_selected, y_train)
    
    # Evaluate
    comparison_df = classifier.evaluate_models(X_test_selected, y_test)
    
    # Generate plots
    classifier.plot_results()
    
    # Get best model
    best_model_name, _ = classifier.get_best_model()
    print(f"\n🏆 Best Model: {best_model_name}")
    print(f"   Accuracy: {classifier.results[best_model_name]['accuracy']*100:.2f}%")
    print(f"   F1-Score: {classifier.results[best_model_name]['f1_score']*100:.2f}%")
    
    # Save model
    classifier.save_model()
    
    # Export detailed report
    classifier.export_detailed_report()
    
    # Batch prediction demo (if test file exists)
    import os
    if os.path.exists('test_samples.csv'):
        print("\n" + "="*60)
        print("BONUS: Batch Prediction Demo")
        print("="*60)
        classifier.predict_batch('test_samples.csv')
    
    print("\n" + "="*60)
    print("✅ PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\n📁 Generated Files:")
    print("   results/           - All visualization plots")
    print("   saved_models/      - Trained model files")
    print("   model_report.txt   - Detailed performance report")
    print("   batch_predictions.csv - Prediction results")
    print("="*60)
    
    return classifier


if __name__ == "__main__":
    classifier = main()
