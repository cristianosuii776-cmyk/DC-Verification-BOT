#!/bin/bash

echo "==================================="
echo "Discord Verification Bot Setup"
echo "==================================="
echo ""

echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env"
echo "2. Fill in your Discord and reCAPTCHA credentials"
echo "3. Run the bot: python bot.py"
echo "4. In another terminal, run the dashboard: cd dashboard && python app.py"
echo ""
echo "For detailed setup instructions, see README.md"
