#!/bin/bash
# Basic Language Model Training Example
# This script demonstrates the complete workflow

set -e  # Exit on error

echo "==================================="
echo "NewLM Basic Training Example"
echo "==================================="

# Create sample data directory
mkdir -p sample_data
cd sample_data

# 1. Create sample training corpus
echo "Step 1: Creating sample training corpus..."
cat > train.txt << 'EOF'
the cat sat on the mat
the dog sat on the floor
a cat sat on a chair
the mat was on the floor
a dog was on the chair
the cat and the dog
the chair and the mat
EOF

# 2. Create sample test corpus
echo "Step 2: Creating sample test corpus..."
cat > test.txt << 'EOF'
the cat sat on the chair
a dog sat on the mat
EOF

# 3. Extract n-gram counts
echo "Step 3: Extracting n-gram counts..."
../../bin/ng-count train.txt -n 3 -o counts.txt

echo "Sample counts (first 10 lines):"
head -10 counts.txt

# 4. Train language model with Kneser-Ney smoothing
echo "Step 4: Training 3-gram model with Kneser-Ney smoothing..."
python ../../scripts/train_lm.py \
    --counts counts.txt \
    --order 3 \
    --smoothing kn \
    --output model.arpa

echo "Model trained successfully!"
echo "Sample from ARPA file:"
head -20 model.arpa

# 5. Evaluate on test set
echo "Step 5: Evaluating perplexity on test set..."
python ../../scripts/query_lm.py \
    model.arpa \
    --test test.txt \
    --perplexity

echo ""
echo "==================================="
echo "Example complete!"
echo "==================================="
echo ""
echo "Files created in sample_data/:"
echo "  - train.txt: Training corpus"
echo "  - test.txt: Test corpus"
echo "  - counts.txt: Extracted n-gram counts"
echo "  - model.arpa: Trained language model"
echo ""
echo "Try interactive querying:"
echo "  python ../../scripts/query_lm.py model.arpa"
