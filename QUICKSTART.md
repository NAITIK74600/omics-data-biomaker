# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Generate Sample Data
```powershell
python generate_sample_data.py
```

### Step 3: Run Web App
```powershell
streamlit run app.py
```

That's it! Your cancer classification app will open in your browser. 🎉

---

## 📋 What Each File Does

- **app.py**: Streamlit web application (USER INTERFACE)
- **cancer_classifier.py**: ML pipeline (CORE LOGIC)
- **generate_sample_data.py**: Creates sample dataset (DATA GENERATOR)
- **requirements.txt**: Required Python packages (DEPENDENCIES)

---

## 🎯 For Quick Testing

1. Run: `python generate_sample_data.py`
2. Run: `streamlit run app.py`
3. Upload `cancer_data.csv` in the app
4. Click "Train Model"
5. Go to "Prediction" tab and upload `test_samples.csv`

---

## ⚡ Command Line Alternative

If you prefer command line:
```powershell
python cancer_classifier.py
```

Results will be saved in `results/` folder.

---

## 🆘 Need Help?

Check README.md for detailed documentation.
