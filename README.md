# 1. Install dependencies
pip install -r requirements.txt

# 2. Download spam dataset → save as data/raw/spam.csv

# 3. Train the model
python app.py --train

# 4. Test it!
python app.py --check "You won a FREE iPhone! Click now!" --sender "scam@fake.com"
