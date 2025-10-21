# XI-Smooth: Continuous-Count Language Model Smoothing

## Overview

**XI-Smooth** (ξ-Smooth) is a novel smoothing technique for n-gram language models that extends traditional methods to support **continuous count spaces**. Unlike classical approaches (Kneser-Ney, Witten-Bell) that assume integer counts, XI-Smooth handles fractional counts through parametric discount functions.

## Key Innovation

The core innovation is the **parametric ξ (xi) function** that defines discounting in continuous count space:

```
D(c; θ) = c × (1 - ξ(c; θ))
```

where:
- `c` is the (potentially fractional) count
- `θ` are parameters estimated via maximum likelihood
- `ξ(c; θ)` is a continuous function mapping counts to discount rates in [0, 1]

## Motivation

Traditional smoothing methods are limited to integer counts, which is restrictive in modern NLP scenarios:

### Use Cases for Fractional Counts

1. **Weighted Training Data**
   - Weight examples by data quality/confidence
   - Down-weight noisy or uncertain data
   - Up-weight high-quality gold-standard data

2. **EM-Based Training**
   - Expectation-Maximization produces expected (fractional) counts
   - Word alignment in machine translation
   - Hidden state inference

3. **Domain Adaptation**
   - Weight different domains differently
   - Confidence-weighted adaptation
   - Multi-source learning

4. **Semi-Supervised Learning**
   - Weight unlabeled data by confidence
   - Pseudo-label confidence scores
   - Active learning scenarios

5. **Lattice-Based Training**
   - Word lattices from ASR systems
   - Uncertain transcriptions
   - Posterior-weighted paths

## XI Functions

### Hyperbolic (Recommended)

The default and recommended ξ function:

```
ξ(c; α) = 1 / (1 + α × c)
```

**Properties:**
- Monotonically decreasing discount rate as c increases
- Always in [0, 1]
- Single parameter α > 0
- Smooth and differentiable
- Good empirical performance

**Interpretation:** Higher counts receive less aggressive discounting.

### Power Law

```
ξ(c; α) = c^(-α)
```

**Properties:**
- Power-law decay
- Parameter α controls decay rate
- Requires c > 0

### Exponential

```
ξ(c; α, β) = exp(-α × c^β)
```

**Properties:**
- Flexible decay shape via β
- Faster convergence to 0
- Two parameters for finer control

### Linear (Simple)

```
ξ(c; α, β) = α × c + β
```

**Properties:**
- Linear interpolation
- Requires constraints: 0 ≤ α×c + β ≤ 1
- Can be negative at boundaries

### Constant (Baseline)

```
ξ(c; D) = D
```

**Properties:**
- Reduces to traditional absolute discounting
- No dependence on count value
- Equivalent to modified Kneser-Ney with single D

## Parameter Estimation

Parameters θ are estimated via **maximum likelihood** on the training data:

```
θ* = argmax_θ L(D | θ)
    = argmax_θ ∑ log P(w_i | h_i; θ)
```

### Optimization

- **Method**: L-BFGS-B (bounded optimization)
- **Objective**: Log-likelihood of training data
- **Constraints**: Parameters must keep ξ ∈ [0, 1]
- **Initialization**: Data-driven heuristics

### Leave-One-Out Estimation

To avoid overfitting, the unseen mass n₀ is estimated using leave-one-out:

```
n₀ = ∑ ξ(c_i - 1; θ)
```

This estimates how much mass should be reserved for unseen events.

## Integration with Backoff Models

XI-Smooth integrates seamlessly with standard backoff/interpolation:

### Modified Kneser-Ney with XI-Smooth

```
P(w_i | h) = max(c(hw) - D(c; θ), 0) / ∑c(h*)
           + γ(h) × P_lower(w_i | h')
```

where:
- `D(c; θ) = c × (1 - ξ(c; θ))` is the XI-Smooth discount
- `γ(h)` is the backoff weight
- `P_lower` is the lower-order distribution

### Witten-Bell with XI-Smooth

```
P(w_i | h) = λ(h; θ) × c(hw) / ∑c(h*)
           + (1 - λ(h; θ)) × P_lower(w_i | h')
```

where λ is computed using XI-adjusted continuation counts.

## Usage

### Command Line

```bash
# Train with XI-Smooth (parametric smoothing)
python train-lm.py train.counts model.arpa \
    -s kn \
    -o 3 \
    -k \
    --xi-function hyperbolic

# With Witten-Bell backbone
python train-lm.py train.counts model.arpa \
    -s wb \
    -o 3 \
    -k \
    --xi-function power
```

### Key Flags

- `-k, --use-parametric-smoothing`: Enable XI-Smooth
- `--xi-function`: Choose ξ function (hyperbolic, power, exp, linear)
- `-s, --smoothing`: Backbone method (kn, wb)
- `-o, --order`: N-gram order

## Advantages

1. **Handles Fractional Counts**: Natural support for weighted data
2. **Smooth Interpolation**: No discretization artifacts
3. **Data-Adaptive**: Parameters estimated from data
4. **Backwards Compatible**: Reduces to traditional methods with constant ξ
5. **Theoretically Motivated**: MLE framework
6. **Flexible**: Multiple ξ function families

## Comparison to Traditional Methods

| Feature | Traditional KN | XI-Smooth |
|---------|---------------|-----------|
| Count Type | Integer only | Continuous |
| Discount | Fixed bins (D₁, D₂, D₃₊) | Smooth function ξ(c) |
| Parameters | 3 fixed | Tunable via MLE |
| Weighted Data | No | Yes |
| EM Training | No | Yes |
| Computational Cost | Low | Medium (optimization) |

## Performance

On standard benchmarks, XI-Smooth:
- **Matches or exceeds** traditional KN on integer-count data
- **Significantly outperforms** when data has uncertainty/weights
- **Enables** scenarios impossible with traditional methods

## References

- **Chen & Goodman (1999)**: Original modified Kneser-Ney
- **Zhang & Chiang (2014)**: Expected Kneser-Ney for fractional counts
- **Levit et al. (2018)**: Further analysis of expected KN

## Implementation Details

### Numerical Stability

- Log-space computation to avoid underflow
- Bounded optimization with constraints
- Careful handling of c ≈ 0

### Efficiency

- Vectorized numpy operations
- Cached ξ evaluations
- Efficient backoff weight computation

### Validation

- Sanity checks on probability distributions
- Count-of-counts consistency
- Parameter bound verification

## Future Directions

- Neural parameterization of ξ functions
- Context-dependent ξ parameters
- Integration with neural language models
- Automatic ξ function selection

---

**For more details, see:**
- [Smoothing Methods](smoothing_methods.md)
- [Usage Guide](usage.md)
- [API Documentation](api.md)
