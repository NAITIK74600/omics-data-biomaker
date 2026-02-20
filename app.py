"""
Cancer Classification Streamlit Web App
Interactive interface for cancer prediction using omics data
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from cancer_classifier import CancerClassifier
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Cancer Classification App",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1E88E5;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        color: #155724;
    }
    .stButton>button {
        width: 100%;
        background-color: #1E88E5;
        color: white;
        font-size: 1.1rem;
        font-weight: bold;
        padding: 0.5rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'classifier' not in st.session_state:
    st.session_state.classifier = None
if 'trained' not in st.session_state:
    st.session_state.trained = False
if 'comparison_df' not in st.session_state:
    st.session_state.comparison_df = None

def main():
    # Header
    st.markdown('<p class="main-header">🧬 Cancer Classification System</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">ML-powered Omics Data Analysis for Cancer Detection</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/dna.png", width=80)
        st.title("📋 Navigation")
        
        page = st.radio(
            "Select Page:",
            ["🏠 Home", "📊 Train Model", "🔮 Prediction", "📈 Results"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.info("""
        This app uses machine learning to classify cancer samples based on gene expression data.
        
        **Features:**
        - Upload CSV dataset
        - Train 6+ ML models
        - Cross-validation
        - Feature selection & correlation
        - Interactive predictions
        - Batch prediction tool
        - Model saving/loading
        - Comprehensive reports
        - Advanced evaluation metrics
        """)
        
        st.markdown("---")
        st.markdown("### 🎓 Project Info")
        st.markdown("""
        **Technology Stack:**
        - Python
        - Scikit-learn
        - Streamlit
        - Pandas & NumPy
        """)
    
    # Main content based on selected page
    if page == "🏠 Home":
        show_home_page()
    elif page == "📊 Train Model":
        show_training_page()
    elif page == "🔮 Prediction":
        show_prediction_page()
    elif page == "📈 Results":
        show_results_page()

def show_home_page():
    st.header("Welcome to Cancer Classification System! 👋")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Project Overview")
        st.write("""
        This application demonstrates a complete machine learning pipeline for cancer classification using omics data (gene expression).
        
        **Key Highlights:**
        
        1. **High-Dimensional Data Handling**
           - Processes datasets with 20,000+ genes
           - Reduces to top 50 most important features
        
        2. **Multiple ML Models**
           - Logistic Regression
           - Random Forest
           - Support Vector Machine (SVM)
        
        3. **Comprehensive Evaluation**
           - Accuracy metrics
           - Confusion matrices
           - ROC curves
           - Feature importance analysis
        """)
    
    with col2:
        st.markdown("### 🚀 How to Use")
        st.write("""
        **Step 1:** Prepare your data
        - CSV format with gene expression values
        - Include a 'label' column (Cancer/Normal)
        
        **Step 2:** Train the model
        - Upload your CSV file
        - Click "Train Model"
        - Wait for training to complete
        
        **Step 3:** View results
        - Check accuracy scores
        - Analyze confusion matrices
        - View ROC curves
        - See top important genes
        
        **Step 4:** Make predictions
        - Upload new samples
        - Get instant predictions
        - View prediction probabilities
        """)
    
    st.markdown("---")
    
    # Dataset format example
    st.markdown("### 📄 Expected Dataset Format")
    
    example_data = {
        'gene_1': [2.5, 1.2, 3.1, 0.8],
        'gene_2': [1.8, 2.9, 0.7, 2.3],
        'gene_3': [3.2, 1.5, 2.8, 1.9],
        '...': ['...', '...', '...', '...'],
        'gene_20000': [1.1, 2.4, 1.7, 3.0],
        'label': ['Cancer', 'Normal', 'Cancer', 'Normal']
    }
    
    st.dataframe(pd.DataFrame(example_data), use_container_width=True)
    
    st.info("💡 **Tip:** Don't have a dataset? Use the sample data generator to create synthetic data for testing!")

def show_training_page():
    st.header("📊 Train Classification Models")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📁 Upload Dataset")
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload a CSV file with gene expression data and labels"
        )
    
    with col2:
        st.markdown("### ⚙️ Settings")
        n_features = st.slider(
            "Number of features to select:",
            min_value=10,
            max_value=200,
            value=50,
            step=10,
            help="Reduce high-dimensional data to top N features"
        )
    
    if uploaded_file is not None:
        # Display file info
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        
        # Preview data
        with st.expander("👁️ Preview Dataset"):
            df = pd.read_csv(uploaded_file)
            st.write(f"**Shape:** {df.shape[0]} samples × {df.shape[1]} columns")
            st.dataframe(df.head(10), use_container_width=True)
            
            # Reset file pointer
            uploaded_file.seek(0)
        
        # Train button
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            train_button = st.button("🚀 Train Models", type="primary", use_container_width=True)
        
        if train_button:
            # Save uploaded file temporarily
            with open('temp_data.csv', 'wb') as f:
                f.write(uploaded_file.getvalue())
            
            # Training process
            with st.spinner('🔄 Training in progress... Please wait...'):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    # Initialize classifier
                    status_text.text("Initializing classifier...")
                    progress_bar.progress(10)
                    classifier = CancerClassifier(n_features=n_features)
                    
                    # Load data
                    status_text.text("Loading dataset...")
                    progress_bar.progress(20)
                    X, y = classifier.load_data('temp_data.csv')
                    
                    # Preprocess
                    status_text.text("Preprocessing data...")
                    progress_bar.progress(35)
                    X_train, X_test, y_train, y_test = classifier.preprocess_data(X, y)
                    
                    # Feature selection
                    status_text.text("Selecting important features...")
                    progress_bar.progress(50)
                    X_train_selected, X_test_selected = classifier.feature_selection(
                        X_train, y_train, X_test
                    )
                    
                    # Train models
                    status_text.text("Training models (Logistic Regression, Random Forest, SVM)...")
                    progress_bar.progress(70)
                    classifier.train_models(X_train_selected, y_train)
                    
                    # Evaluate
                    status_text.text("Evaluating models...")
                    progress_bar.progress(85)
                    comparison_df = classifier.evaluate_models(X_test_selected, y_test)
                    
                    # Generate plots
                    status_text.text("Generating visualizations...")
                    progress_bar.progress(95)
                    classifier.plot_results()
                    
                    progress_bar.progress(100)
                    status_text.text("Training completed!")
                    
                    # Save to session state
                    st.session_state.classifier = classifier
                    st.session_state.trained = True
                    st.session_state.comparison_df = comparison_df
                    
                    # Success message
                    st.balloons()
                    st.success("🎉 Training completed successfully!")
                    
                    # Display results
                    st.markdown("---")
                    st.markdown("### 📊 Training Results")
                    
                    # Model comparison - show top 3 models
                    top_models = sorted(classifier.results.items(), 
                                       key=lambda x: x[1]['accuracy'], reverse=True)[:3]
                    col1, col2, col3 = st.columns(3)
                    for idx, (model_name, result) in enumerate(top_models):
                        with [col1, col2, col3][idx]:
                            st.metric(
                                label=f"{'🏆' if idx == 0 else '🤖'} {model_name}",
                                value=f"{result['accuracy']*100:.2f}%",
                                delta=f"F1: {result['f1_score']*100:.2f}%"
                            )
                    
                    # Best model with detailed metrics
                    best_model_name, _ = classifier.get_best_model()
                    st.markdown(f"### 🏆 Best Model: **{best_model_name}**")
                    
                    best_result = classifier.results[best_model_name]
                    metric_cols = st.columns(5)
                    metric_cols[0].metric("Accuracy", f"{best_result['accuracy']*100:.1f}%")
                    metric_cols[1].metric("Precision", f"{best_result['precision']*100:.1f}%")
                    metric_cols[2].metric("Recall", f"{best_result['recall']*100:.1f}%")
                    metric_cols[3].metric("F1-Score", f"{best_result['f1_score']*100:.1f}%")
                    if best_result['cv_score']:
                        metric_cols[4].metric("CV Score", f"{best_result['cv_score']*100:.1f}%")
                    
                    # Top features
                    st.markdown("### 🎯 Top 10 Most Important Genes")
                    top_genes = classifier.feature_importance_df.head(10)
                    
                    fig, ax = plt.subplots(figsize=(10, 5))
                    ax.barh(range(len(top_genes)), top_genes['importance'], color='steelblue')
                    ax.set_yticks(range(len(top_genes)))
                    ax.set_yticklabels(top_genes['feature'])
                    ax.set_xlabel('Importance Score')
                    ax.set_title('Top 10 Most Important Features')
                    ax.invert_yaxis()
                    st.pyplot(fig)
                    plt.close()
                    
                    # Save model button
                    st.markdown("---")
                    st.markdown("### 💾 Save Trained Model")
                    if st.button("💾 Save Model to Disk", use_container_width=True):
                        model_path, preprocess_path, metadata_path = classifier.save_model()
                        st.success("✅ Model saved successfully!")
                        st.code(f"Model: {model_path}\nPreprocessing: {preprocess_path}\nMetadata: {metadata_path}")
                    
                    # Export report button
                    if st.button("📄 Export Detailed Report", use_container_width=True):
                        report_path = classifier.export_detailed_report()
                        st.success(f"✅ Report saved to: {report_path}")
                        with open(report_path, 'r') as f:
                            st.download_button(
                                label="📥 Download Report",
                                data=f.read(),
                                file_name="model_report.txt",
                                mime="text/plain"
                            )
                    
                except Exception as e:
                    st.error(f"❌ Error during training: {str(e)}")
                    st.error("Please check your dataset format and try again.")
    
    else:
        st.info("👆 Please upload a CSV file to begin training")

def show_prediction_page():
    st.header("🔮 Make Predictions")
    
    if not st.session_state.trained:
        st.warning("⚠️ Please train a model first before making predictions!")
        st.info("👈 Go to the 'Train Model' page to train your model.")
        return
    
    classifier = st.session_state.classifier
    
    st.markdown("### 📁 Upload Sample for Prediction")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        prediction_file = st.file_uploader(
            "Upload CSV with gene expression values",
            type=['csv'],
            key='prediction_file',
            help="CSV file with the same gene columns as training data (without label column)"
        )
    
    with col2:
        st.markdown("### 📋 Available Models")
        best_model_name, _ = classifier.get_best_model()
        st.success(f"Using: **{best_model_name}**")
        st.info(f"Accuracy: **{classifier.results[best_model_name]['accuracy']*100:.2f}%**")
    
    if prediction_file is not None:
        try:
            # Load prediction data
            df_pred = pd.read_csv(prediction_file)
            
            st.success(f"✅ Loaded {len(df_pred)} sample(s)")
            
            with st.expander("👁️ Preview Data"):
                st.dataframe(df_pred.head(), use_container_width=True)
            
            # Predict button
            if st.button("🔮 Predict", type="primary", use_container_width=True):
                with st.spinner("Making predictions..."):
                    predictions = []
                    probabilities = []
                    
                    for idx in range(len(df_pred)):
                        sample = df_pred.iloc[[idx]]
                        pred_label, pred_proba = classifier.predict_new_sample(sample)
                        predictions.append(pred_label)
                        probabilities.append(pred_proba)
                    
                    # Display results
                    st.markdown("---")
                    st.markdown("### 📊 Prediction Results")
                    
                    results_df = pd.DataFrame({
                        'Sample': [f"Sample {i+1}" for i in range(len(predictions))],
                        'Prediction': predictions,
                        'Confidence (%)': [max(prob)*100 for prob in probabilities],
                        'Cancer Probability (%)': [prob[1]*100 if len(prob) > 1 else prob[0]*100 
                                                  for prob in probabilities],
                        'Normal Probability (%)': [prob[0]*100 if len(prob) > 1 else (100-prob[0]*100) 
                                                  for prob in probabilities]
                    })
                    
                    st.dataframe(results_df, use_container_width=True)
                    
                    # Visualization
                    st.markdown("### 📈 Prediction Confidence")
                    
                    fig, ax = plt.subplots(figsize=(10, 6))
                    x = range(len(predictions))
                    colors = ['#FF6B6B' if pred == 'Cancer' else '#4ECDC4' for pred in predictions]
                    
                    bars = ax.bar(x, [max(prob)*100 for prob in probabilities], color=colors, alpha=0.7)
                    ax.set_xlabel('Sample')
                    ax.set_ylabel('Confidence (%)')
                    ax.set_title('Prediction Confidence by Sample')
                    ax.set_xticks(x)
                    ax.set_xticklabels([f"S{i+1}" for i in x])
                    ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
                    ax.set_ylim(0, 100)
                    
                    # Add value labels
                    for bar in bars:
                        height = bar.get_height()
                        ax.text(bar.get_x() + bar.get_width()/2., height,
                               f'{height:.1f}%', ha='center', va='bottom')
                    
                    st.pyplot(fig)
                    plt.close()
                    
                    # Download results
                    csv = results_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Results (CSV)",
                        data=csv,
                        file_name="prediction_results.csv",
                        mime="text/csv"
                    )
                    
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.error("Please ensure the CSV has the same gene columns as training data.")
    
    else:
        st.info("👆 Upload a CSV file with gene expression data to make predictions")

def show_results_page():
    st.header("📈 Detailed Results & Analysis")
    
    if not st.session_state.trained:
        st.warning("⚠️ Please train a model first to view results!")
        st.info("👈 Go to the 'Train Model' page to train your model.")
        return
    
    classifier = st.session_state.classifier
    
    # Tabs for different visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Model Comparison", 
        "🎯 Confusion Matrices", 
        "📈 ROC Curves", 
        "🧬 Feature Analysis",
        "📦 Batch Prediction"
    ])
    
    with tab1:
        st.markdown("### 🤖 Model Performance Comparison")
        
        # Create comprehensive comparison table
        comparison_data = []
        for name, result in classifier.results.items():
            row = {
                'Model': name,
                'Accuracy (%)': f"{result['accuracy']*100:.2f}",
                'Precision (%)': f"{result['precision']*100:.2f}",
                'Recall (%)': f"{result['recall']*100:.2f}",
                'F1-Score (%)': f"{result['f1_score']*100:.2f}",
                'MCC': f"{result['mcc']:.4f}"
            }
            if result['roc_auc']:
                row['ROC-AUC'] = f"{result['roc_auc']:.4f}"
            if result['cv_score']:
                row['CV Score (%)'] = f"{result['cv_score']*100:.2f}"
            comparison_data.append(row)
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(
            comparison_df.style.highlight_max(axis=0, subset=['Accuracy (%)', 'F1-Score (%)'], color='lightgreen'),
            use_container_width=True,
            hide_index=True
        )
        
        # Cross-validation scores
        if classifier.cv_scores:
            st.markdown("### 📊 Cross-Validation Scores")
            cv_data = []
            for name, scores in classifier.cv_scores.items():
                cv_data.append({
                    'Model': name,
                    'Mean CV Score (%)': f"{scores['mean']*100:.2f}",
                    'Std Dev (%)': f"{scores['std']*100:.2f}",
                    'Min Score (%)': f"{min(scores['scores'])*100:.2f}",
                    'Max Score (%)': f"{max(scores['scores'])*100:.2f}"
                })
            st.dataframe(pd.DataFrame(cv_data), use_container_width=True, hide_index=True)
        
        # Bar chart
        try:
            st.image('results/model_comparison.png', use_container_width=True)
        except:
            # Create comparison chart if not exists
            fig, ax = plt.subplots(figsize=(12, 6))
            models = [r['Model'] for r in comparison_data]
            accuracies = [float(r['Accuracy (%)']) for r in comparison_data]
            bars = ax.bar(models, accuracies, color='steelblue', alpha=0.7)
            ax.set_ylabel('Accuracy (%)')
            ax.set_title('Model Accuracy Comparison')
            ax.set_ylim(0, 100)
            plt.xticks(rotation=45, ha='right')
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}%', ha='center', va='bottom')
            
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
        
        # Best model highlight
        best_model_name, _ = classifier.get_best_model()
        best_accuracy = classifier.results[best_model_name]['accuracy'] * 100
        
        col1, col2, col3 = st.columns(3)
        with col2:
            st.markdown(f"""
            <div class="success-box">
                <h3 style="margin:0;">🏆 Best Model</h3>
                <h2 style="margin:0; color: #155724;">{best_model_name}</h2>
                <h1 style="margin:0; color: #155724;">{best_accuracy:.2f}%</h1>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        st.markdown("### 🎯 Confusion Matrices")
        st.write("Shows how well each model distinguishes between Cancer and Normal samples")
        
        try:
            st.image('results/confusion_matrices.png', use_container_width=True)
        except:
            st.info("Confusion matrices not available")
        
        # Explanation
        with st.expander("ℹ️ How to Read Confusion Matrix"):
            st.write("""
            - **Top-left (TN)**: Correctly predicted Normal samples
            - **Top-right (FP)**: Normal samples incorrectly predicted as Cancer
            - **Bottom-left (FN)**: Cancer samples incorrectly predicted as Normal
            - **Bottom-right (TP)**: Correctly predicted Cancer samples
            
            Higher diagonal values = Better performance
            """)
    
    with tab3:
        st.markdown("### 📈 ROC Curves")
        st.write("Receiver Operating Characteristic curves showing model discrimination ability")
        
        try:
            st.image('results/roc_curves.png', use_container_width=True)
        except:
            st.info("ROC curves not available")
        
        # AUC scores
        st.markdown("#### 📊 AUC Scores")
        auc_data = []
        for name, result in classifier.results.items():
            auc_data.append({
                'Model': name,
                'AUC Score': f"{result['roc_auc']:.4f}",
                'Performance': '🟢 Excellent' if result['roc_auc'] > 0.9 
                              else '🟡 Good' if result['roc_auc'] > 0.8 
                              else '🟠 Fair'
            })
        st.table(pd.DataFrame(auc_data))
        
        with st.expander("ℹ️ Understanding ROC & AUC"):
            st.write("""
            - **ROC Curve**: Shows trade-off between True Positive Rate and False Positive Rate
            - **AUC (Area Under Curve)**: Summary measure of classification performance
            - **AUC = 1.0**: Perfect classifier
            - **AUC = 0.5**: Random classifier
            - **Higher AUC = Better performance**
            """)
    
    with tab4:
        st.markdown("### 🧬 Feature Importance & Correlation Analysis")
        st.write("Analysis of genes that contribute most to cancer classification")
        
        # Feature importance plot
        st.markdown("#### 📊 Feature Importance (Random Forest)")
        try:
            st.image('results/feature_importance.png', use_container_width=True)
        except:
            st.info("Feature importance plot not available")
        
        # Feature correlation heatmap
        st.markdown("#### 🔗 Feature Correlation Heatmap")
        try:
            st.image('results/feature_correlations.png', use_container_width=True)
        except:
            st.info("Feature correlation analysis not available")
        
        # Top features table
        st.markdown("#### 📋 Top 20 Most Important Genes")
        top_20_features = classifier.feature_importance_df.head(20)
        
        # Add rank
        top_20_features = top_20_features.copy()
        top_20_features.insert(0, 'Rank', range(1, len(top_20_features) + 1))
        top_20_features['importance'] = top_20_features['importance'].round(4)
        
        st.dataframe(
            top_20_features.style.background_gradient(subset=['importance'], cmap='Blues'),
            use_container_width=True,
            hide_index=True
        )
        
        # Download feature importance
        csv = classifier.feature_importance_df.to_csv(index=False)
        st.download_button(
            label="📥 Download All Feature Importances (CSV)",
            data=csv,
            file_name="feature_importance.csv",
            mime="text/csv"
        )
        
        # Selected features
        st.markdown("#### ✅ Selected Features for Model Training")
        st.info(f"**{len(classifier.selected_features)}** features were selected using SelectKBest method")
        
        with st.expander("View Selected Features"):
            selected_df = pd.DataFrame({
                'Feature Name': classifier.selected_features
            })
            st.dataframe(selected_df, use_container_width=True, hide_index=True)
    
    with tab5:
        st.markdown("### 📦 Batch Prediction Tool")
        st.write("Upload multiple samples and get predictions for all at once")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            batch_file = st.file_uploader(
                "Upload CSV for batch prediction",
                type=['csv'],
                key='batch_file',
                help="CSV file with gene expression values (without label column)"
            )
        
        with col2:
            st.markdown("### 📋 Current Model")
            best_model_name, _ = classifier.get_best_model()
            st.success(f"**{best_model_name}**")
            st.info(f"Accuracy: **{classifier.results[best_model_name]['accuracy']*100:.2f}%**")
        
        if batch_file is not None:
            # Save uploaded file
            with open('temp_batch.csv', 'wb') as f:
                f.write(batch_file.getvalue())
            
            if st.button("🔮 Predict Batch", type="primary", use_container_width=True):
                with st.spinner("Making predictions on batch..."):
                    try:
                        results_df = classifier.predict_batch('temp_batch.csv', 'batch_results.csv')
                        
                        st.success(f"✅ Predictions completed for {len(results_df)} samples!")
                        
                        # Display results
                        st.markdown("### 📊 Prediction Results")
                        st.dataframe(results_df, use_container_width=True, hide_index=True)
                        
                        # Summary
                        st.markdown("### 📈 Summary Statistics")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**Prediction Distribution:**")
                            pred_counts = results_df['Prediction'].value_counts()
                            for label, count in pred_counts.items():
                                st.metric(label, count, f"{count/len(results_df)*100:.1f}%")
                        
                        with col2:
                            st.markdown("**Confidence Statistics:**")
                            st.metric("Average Confidence", f"{results_df['Confidence (%)'].mean():.1f}%")
                            st.metric("Min Confidence", f"{results_df['Confidence (%)'].min():.1f}%")
                            st.metric("Max Confidence", f"{results_df['Confidence (%)'].max():.1f}%")
                        
                        # Visualization
                        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
                        
                        # Prediction distribution
                        pred_counts.plot(kind='bar', ax=ax1, color=['steelblue', 'coral'])
                        ax1.set_title('Prediction Distribution')
                        ax1.set_ylabel('Count')
                        ax1.set_xlabel('Prediction')
                        
                        # Confidence distribution
                        ax2.hist(results_df['Confidence (%)'], bins=20, color='steelblue', alpha=0.7, edgecolor='black')
                        ax2.set_title('Confidence Distribution')
                        ax2.set_xlabel('Confidence (%)')
                        ax2.set_ylabel('Frequency')
                        ax2.axvline(results_df['Confidence (%)'].mean(), color='red', linestyle='--', label='Mean')
                        ax2.legend()
                        
                        plt.tight_layout()
                        st.pyplot(fig)
                        plt.close()
                        
                        # Download button
                        csv_data = results_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Batch Results (CSV)",
                            data=csv_data,
                            file_name="batch_predictions.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                        
                        # Clean up
                        import os
                        if os.path.exists('temp_batch.csv'):
                            os.remove('temp_batch.csv')
                        
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        st.error("Please ensure the CSV has the same gene columns as training data.")
        else:
            st.info("👆 Upload a CSV file to perform batch predictions")
            
            # Show example
            with st.expander("📋 Example Batch File Format"):
                st.write("Your batch file should have the same gene columns as the training data:")
                example_cols = classifier.feature_names[:5] if len(classifier.feature_names) > 5 else classifier.feature_names
                example_data = {col: [1.2, 2.3, 1.8] for col in example_cols}
                example_data['...'] = ['...', '...', '...']
                st.dataframe(pd.DataFrame(example_data))

if __name__ == "__main__":
    main()
