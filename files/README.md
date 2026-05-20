# 🚨 SPAM-EMAIL-DETECTION

An ML-powered spam detection system that automatically detects, blocks, and cleans up spam from email, SMS, and social media.

## Features

- 🤖 **ML Classification** — Naive Bayes / SVM model trained on real spam data
- 🚫 **Auto-block** senders the moment spam is detected
- 📁 **Move to spam folder** with full metadata tracking
- 🔔 **Alerts** — console + optional email notifications
- 🗑️ **Auto-delete after 30 days** — scheduled cleanup

## Project Structure

```
SPAM-EMAIL-DETECTION/
├── app.py                  # Main entry point
├── requirements.txt
├── .env.example
├── src/
│   ├── preprocess.py       # Text cleaning + TF-IDF vectorizer
│   ├── train.py            # Train the ML model
│   ├── predict.py          # Classify new messages
│   ├── actions.py          # Block sender + move to spam folder
│   ├── alert.py            # Console + email alerts
│   └── scheduler.py        # 30-day auto-delete
└── data/
    ├── raw/                # Training dataset
    ├── spam_folder/        # Spam messages (auto-deleted after 30 days)
    ├── spam_log.json       # Tracks all spam + delete dates
    ├── blocked_senders.json
    └── alert_log.json
```

## Setup

```bash
# 1. Clone and enter project
git clone https://github.com/YOUR_USERNAME/SPAM-EMAIL-DETECTION.git
cd SPAM-EMAIL-DETECTION

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download NLTK data
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"

# 5. Copy env config (optional — for email alerts)
cp .env.example .env
# Edit .env with your SMTP credentials
```

## Usage

```bash
# Train the model (do this first!)
python app.py --train

# Check a message
python app.py --check "Congratulations! You won a $1000 gift card!" \
              --sender "spam@fake.com" \
              --source email

# Run 30-day auto-delete cleanup
python app.py --cleanup

# Preview what would be deleted (no actual deletion)
python app.py --cleanup --dry-run

# View stats
python app.py --stats
```

## Auto-delete Cron Job (Linux/Mac)

Run cleanup every day at 2am:

```bash
crontab -e
# Add this line:
0 2 * * * cd /path/to/SPAM-EMAIL-DETECTION && source venv/bin/activate && python -m src.scheduler
```

## Dataset

The model trains on the [SMS Spam Collection Dataset](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset).

Download and place at `data/raw/spam.csv`.
