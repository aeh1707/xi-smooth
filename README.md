# XI-Smooth: Continuous-Count Language Model Smoothing

A toolkit for training n-gram language models with XI-Smooth (ξ-Smooth), a smoothing technique that supports fractional counts through parametric discount functions.

**Core Formula:** D(c; θ) = c × (1 - ξ(c; θ))

## Key Features

- **Fractional Count Support**: Handles non-integer counts for weighted training data
- **Parametric Discounting**: ξ (xi) functions estimated via maximum likelihood
- **Multiple Backbones**: Kneser-Ney and Witten-Bell smoothing
- **Fast C++ Counting**: Efficient n-gram extraction
- **ARPA Format**: Standard format for compatibility

## Installation

```bash
git clone https://github.com/medmediani/xi-smooth.git
cd xi-smooth
pip install -r requirements.txt
make                    # Compile C++ tools
pip install -e .        # Optional: install package
```

**Requirements:** Python 3.7+, NumPy, SciPy, GCC/Clang with C++11

## Quick Start

```bash
# 1. Count n-grams
./bin/ng-count corpus.txt -n 3 -o counts.txt

# 2. Train with XI-Smooth (parametric discounting)
python scripts/train-lm.py counts.txt model.arpa -s kn -o 3 -k

# 3. Train with traditional smoothing
python scripts/train-lm.py counts.txt model.arpa -s kn -o 3

# 4. Query model
python scripts/query.py model.arpa "the dog"
```

## Usage

### Training

```bash
# Kneser-Ney
python scripts/train-lm.py train.counts model.arpa -s kn -o 4

# Witten-Bell
python scripts/train-lm.py train.counts model.arpa -s wb -o 4

# XI-Smooth with KN (for fractional counts)
python scripts/train-lm.py train.counts model.arpa -s kn -o 4 -k
```

### Python API

```python
from xismooth.io import arpa

# Load and query
lm = arpa.load_lm('model.arpa')
prob = arpa.query_prob(['the', 'dog'], lm)
sent_prob = arpa.get_sent_prob('the dog barks', lm)

# Perplexity
ppl = arpa.compute_perplexity('test.txt', lm)
```

## XI-Smooth Method

Parametric discount function for continuous count spaces:

```
D(c; θ) = c × (1 - ξ(c; θ))
```

Where ξ(c; θ) is a continuous function (e.g., hyperbolic, power law) with parameters θ estimated via MLE.

**Use Cases:**
- Weighted training examples by data quality
- EM-based training with expected counts
- Domain adaptation with confidence weighting
- Semi-supervised learning

**See docs/xi_smooth.md for technical details.**

## Testing

```bash
python tests/test_installation.py
```

## Citation

<!-- ```bibtex
@article{mediani2025xismooth,
  title={XI-Smooth: Parametric Smoothing of Probability Models},
  author={Mediani, Mohammed and others},
  journal={AI Open},
  year={2025}
}
``` -->

## License

BSD 3-Clause License

## Links

- Repository: https://github.com/medmediani/xi-smooth
- Issues: https://github.com/medmediani/xi-smooth/issues
