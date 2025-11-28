# Fixing Installation Issues

## Problem
`pydantic-core` requires building from source, which needs a C compiler.

## Solution Options

### Option 1: Install Build Tools (Recommended)
```bash
sudo dnf install -y gcc python3-devel rust cargo
```

Then retry:
```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
source venv/bin/activate
pip install -r requirements.txt
```

### Option 2: Use Updated Requirements (Already Done)
I've updated `requirements.txt` to use newer versions that may have pre-built wheels.

Try installing again:
```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Option 3: Use Python 3.11 or 3.12
If you have Python 3.11 or 3.12 available, they have better wheel support:

```bash
# Create venv with Python 3.11/3.12
python3.11 -m venv venv
# or
python3.12 -m venv venv

source venv/bin/activate
pip install -r requirements.txt
```

### Option 4: Install Without Building (May Work)
```bash
pip install --only-binary :all: -r requirements.txt
```

This will skip packages that need building, but may fail if wheels aren't available.

