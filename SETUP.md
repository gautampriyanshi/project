# Quick Setup Guide

## 1. Set OpenAI API Key

**Windows PowerShell:**
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

**Windows CMD:**
```cmd
set OPENAI_API_KEY=your-api-key-here
```

**Or create a `.env` file:**
```
OPENAI_API_KEY=your-api-key-here
```

## 2. Verify API Key is Set

```powershell
python -c "import os; print('OPENAI_API_KEY:', 'SET' if os.getenv('OPENAI_API_KEY') else 'NOT SET')"
```

## 3. Start the Server

```powershell
python main.py
```

## 4. Open Browser

Navigate to: `http://localhost:8000`

## Troubleshooting

### "Analyze Profile" button not working:
1. **Check API Key**: Make sure `OPENAI_API_KEY` is set
2. **Check Browser Console**: Press F12, look for JavaScript errors
3. **Check Server Logs**: Look for errors in the terminal

### Common Errors:
- `OPENAI_API_KEY environment variable not set` → Set the API key (see step 1)
- `404 Not Found` → Make sure server is running
- `500 Internal Server Error` → Check server logs for details
